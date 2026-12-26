state: started
started: 2026-12-26 15:36 UTC
heartbeat: 2026-12-26 15:41 UTC
by: HGo8mfaK
outputs: (none yet)

## Plan
Scope: `claude/reconnect-move-by-case` 3a9a7d381..ee26d475a (PR 968), the row MOVE-AFTER-BOTH-DOWN-CAUSE.
1. Order: 3a9a7d381 (theory) dated before run 51965157404's first try; the page's §1-2 unchanged after it except as marked.
2. Every source quote in move-after-an-outage.md opened at its line in quinn-proto 0.11.19 (+ the repo's patches), both branches (`from_previous`, `new`); RFC quotes checked.
3. Raw rows: rerun trace_read.py / by_case.py on the committed rows; recompute the medians, 6/6, 8/8, the 5.0 s sample, smoothed RTT, kB in 0.5 s.
4. The cause named only as far as the trace shows; each candidate's refutation read in the rows.
5. Each §6/§9 result resting on one address marked in reconnect-after-a-loss.md; §9 corrected in place.
6. Code: trace_read.py tests rerun and one mutant; nothing outside the brief changed; workflow rules (permissions, pins, trigger).
Ends "ready to merge: branch, commit" or fix rows and their reviews.

## Resume

2026-12-26 15:41 UTC: 16:05 UTC: every §3 figure recomputed (trace_read.py on run artifact = committed trace-read.jsonl; waits; medians) - hold; 2 tests pass, no-cap mutant survives (M1); §6/§9 other kinds' move results not marked one-address (B1). Next: gate on the branch, findings, fix rows
2026-12-26 15:38 UTC: 15:50 UTC: order checked (3a9a7d381 15:00:35 before run 51965157404 at 15:02:35; §1-2 untouched since); all source quotes opened in patched quinn-proto 0.11.19 and RFC 9000/9002: correct. Next: recompute §3 from rows (trace_read.py, by_case.py read), tests + mutant, §9 marks
2026-12-26 15:36 UTC: claimed. Next: the brief.

## Result
