state: done
started: 2026-12-27 00:26 UTC
heartbeat: 2026-12-27 00:40 UTC
by: w2TejhAs
outputs: claude/list-under-cubic 25ae007c3, PR 1041

## Resume

2026-12-27 00:38 UTC: M1, N1, N2 done; next: gate --quick, PR 1041 body, done.
2026-12-27 00:37 UTC: B1 done at 441a8d149 (merge, lab flag bounded, lever test + mutant 40/40 on merged tree). Next: M1 (bytes ratios in page + under_cubic.py and its test), N1, N2; then PR 1041 body, line doc, done.
2026-12-27 00:26 UTC: claimed. Next: the brief.

## Result

Done on `claude/list-under-cubic` at `25ae007c3`, PR 1041 (draft, into `claude/list-in-the-product`) updated; not merged; no counted run.
B1: the target's tip `13df05f20` merged in (`441a8d149`); `Planner::bounded` sets a lab-only flag that `listed()` also reads. The line doc's conflict was taken from the target, and this branch's entry was added within 12 288 bytes.
The lever's test passes on the merged tree; its mutant (the lever not read) fails, 40 of 40 begun. Lib tests 220 default, 246 lab-levers.
M1: test 4's "written twice" is now named as bytes arrived per byte needed. Set 1, derived: T 1.075, B 1.068, L 1.000. It is printed by `under_cubic.py`; `under_cubic_test.py` checks it on set 1's rows (two mutants fail) and runs in the gate. N1 and N2 as written.
Found: `the_accept_says_list_only_when_offered_or_by_default` is flaky under load on the target's own tip too (2 of 5 runs with CPU burners), so it predates this branch; it is not fixed here.
Not run: the gate stops at prerequisites (no WASM pkg, nothing installed; log `docs/queue/LIST-UNDER-CUBIC-FIX/gate.log`); CI does not run on a PR into this base.
Fixtures: one 4-core cloud container; the numbers are set 1's rows only (r150, 600 × 50 000 B, userspace relay 20 Mbit/s, 170-packet queue).
For the owner: the measuring branch now builds on the list's fixed code, so the owed rerun can use it. One new fact comes out of the existing rows: today's requests send about 7 % of a small-image study's bytes twice, and the list sends none. The verdict is unchanged: the list stays off.
