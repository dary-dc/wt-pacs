state: done
started: 2026-12-27 05:38 UTC
heartbeat: 2026-12-27 05:51 UTC
by: p5xYxhxZ
outputs: ledger 776de1afa (findings); reviewed claude/first-flight-pause-short-queue 751595282, PR 1054, not merged

## Resume

2026-12-27 05:51 UTC: 2026-12-27 06:25 UTC: findings pushed (776de1afa); no blocker, ready to merge 751595282; next: done
2026-12-27 05:42 UTC: 2026-12-27 06:10 UTC: recompute.py/.txt written in the ledger tree (not yet pushed): every median, pair count and §Behind claim matches; corrections read. Next: full link_impair_check.sh on fix and old relay, then findings.md, push, done
2026-12-27 05:41 UTC: 2026-12-27 05:55 UTC: relay check run on fix (refused 1/1, ok), old relay and two mutants (refused 0, FAIL); grep of lab/: no caller passes both; rows' arms, seeds, order match the old files. Next: protocol rule, recompute medians, read corrections, findings.md in docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX-REVIEW/
2026-12-27 05:38 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/first-flight-pause-short-queue`, `751595282` (PR 1054, into `claude/first-picture-under-cubic-restart`); not merged by this row. Findings: `docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX-REVIEW/findings.md` (ledger `776de1afa`).
Holds (measured, `check.txt`): the relay's refusal check passes on the fix, fails on the old relay and two mutants; the 10-packet burst check fails on a mutant that ignores the packet limit; the check's three other FAILs are the same on the old relay. Read: no other `lab/` caller passes two queue limits.
Holds (recomputed by this review's own `recompute.py`, not `summary.py`): 120 rows, 0 void, every row's queue `10 pkts`/`32 pkts`, arms off every banner, seeds and visit order identical to the first q10/q32 files; overflow differs by depth (median 106 / 624 / 1 842–1 920 behind 10 / 32 / 1.29 MB); every median and pair count on the page matches (q32 first picture −198 ms, 0 of 5 worse; q10 −1 223; `iw38k` loses behind 10; no `cubic-restart` arm fills behind 10, 28–60 of 64 frames). The verdict follows the protocol's rule.
m1: behind 10 packets every arm, the default included, stalls; the rule's "frame never shown" clause, read literally, hits all three, and the page should say it reads it against `iw12k` and mark the 10-packet half of the proposal provisional until SHORT-QUEUE-FILL-CAUSE. m2: the page's plain-words second paragraph still has the old ~600→400 ms. m3: no check on `run.mjs` passing one limit (the rows show it did). m4, m5: older wording on overflow ranges; three FAILs in the relay check that came before this change. No fix row: minors only, for the gathering row.
Fixtures and limits: one cloud container; relay checks on loopback; no browser visit re-run; no phone. No output branch of this row's own, so no line doc changed.
For the owner, in plain words: the fix works. The test tool now refuses a contradictory buffer setting, and the "small buffer" runs really used 10 and 32 packets this time. Every figure checks out. A 240 000-byte start is never worse than today's 12 000 in any case tried. The 10-packet result comes from a case where our server stalls at every start size, so treat that half as provisional until the stall's cause is found.
Owner decision: make 240 000 B the initial window under `cubic-restart` (provisional behind 10-packet queues)?
