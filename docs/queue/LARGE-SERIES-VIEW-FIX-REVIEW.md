state: done
started: 2027-01-02 12:54 UTC
heartbeat: 2027-01-02 12:58 UTC
by: TU2UCXBd
outputs: docs/queue/LARGE-SERIES-VIEW-FIX-REVIEW/findings.md on claude/work-ledger; reviewed PR 1116 at 52d8dc48e9

## Plan

Blind review of PR 1116 (claude/large-series-view-fix 52d8dc48e9) against LARGE-SERIES-VIEW-FIX's brief, queue-measure §Reviews (code).
Decided: read the diff against claude/release-v0; rerun the claims; redo the mutants; check nothing outside the brief changed.
(1) wantOrder: equality with the old shift() code, checked independently by a differential script over many n, g, directions, held sets; the 200k timing rerun, old vs new interleaved.
(2) memoryWindow >= 1: the 12000^2 16-bit opening want is [0]; mutate (drop the max) and see the test fail; check no other caller depends on 0.
Simpler form looked for; comment budget; node tests; CI's gate on the PR read; line doc size.
Ends "holds" or fix rows (LARGE-SERIES-VIEW-FIX-FIX and its review, appended with plans). Nothing merged.

## Resume

2027-01-02 12:57 UTC: 2027-01-02 12:57 UTC: findings pushed (holds, m1 m2); next: ledger.py done
2027-01-02 12:54 UTC: claimed. Next: the brief.

## Result

Holds: PR 1116 (claude/large-series-view-fix 52d8dc48e9, draft into claude/release-v0) does the brief and nothing else; no blocker, no fix row; not merged.
(1) wantOrder with a direction reads its sides by index: equal to the parent's on 20 000 seeded random cases (n 1-400, g 1-16, both directions and none, held groups); 200k frames 67-86 ms against the parent's 1.7-6.3 s, interleaved.
(2) memoryWindow at least 1: a 12000² 16-bit frame's window 1 (was 0), opening want [0]; matches the evidence's W = max(W_min, ...).
Mutants redone, five, each fails the suite; controller tests 87/87; comment budget ok; CI green on 52d8dc48e9 (full gate not run here).
Minors: m1 the 100 ms wall-time bound has 1.3x margin (1 s would still catch the quadratic 10x over); m2 design.md Rules l.52 wants "at least one frame".
Fixtures: functions in Node 22 on a 4-core cloud container; no series opened, no browser, no phone.
Findings: docs/queue/LARGE-SERIES-VIEW-FIX-REVIEW/findings.md, with differential.mjs.
For the owner: scrolling a very long series no longer spends seconds choosing what to ask next, and a frame too big for the memory budget is shown instead of a blank view; the order asked is unchanged.
