state: started
started: 2026-12-31 18:53 UTC
heartbeat: 2026-12-31 18:58 UTC
by: Hbxq4xFS
outputs: (none yet)

## Plan

Blind review of LINK-DATA-AUDIT (page.md on the ledger, PR 1106 on claude/link-data-audit at eb56ede9d5), by the brief and its plan.
1. Rows: rerun joint.py, wneeded.py, cond.py and the two summary scripts on the pinned files; diff against out-*.txt; every page figure traced to a row.
2. Sources: each verbatim quote re-found in its source (Ookla README and method guide, M-Lab blog, MacMillan et al., Ray et al.); dates and labels S/M/D/T right.
3. Derivations: each D and T line recomputed (0.8-1.0x, BDP and W, 4 MiB cover, +54..72 ms, c725 queue).
4. Scope: claims stay inside the fixtures (tile means, phones, near server); nothing outside the brief changed in the PR; every use of a changed figure listed (grep docs/).
5. Ends "holds", or fix rows (and their reviews) appended to docs/queue-list-2026-12-30.md. Nothing merged.

## Resume

2026-12-31 18:58 UTC: 19:16 quotes all re-found (Ookla guide, M-Lab blog 2019-03-26); CI green on PR 1106; misses found: what-a-view-asks-for.md:97, asking-policy.md:97, transport-conclusions.md:24 and :1020 carry the corrected figures, not listed. Next: findings.md and the verdict.
2026-12-31 18:57 UTC: 19:10 every page figure traced to out-*.txt and matches; 30 %/19 % under 20 Mbit/s recomputed (0.299/0.189) but in no pushed row; MacMillan, Ray, README quotes re-found verbatim; MacMillan's 90/83 % is BBR both ends, no loss, unstated. Next: Ookla guide, M-Lab blog, the 8 MiB sentence, uses grep, PR scope.
2026-12-31 18:56 UTC: 19:05 pins hash OK; joint.py, wneeded.py, cond.py rerun on the pinned tiles: outputs identical to the pushed out-*.txt. Next: trace every page figure to a row, the quotes, the D lines, PR 1106's diff.
2026-12-31 18:53 UTC: claimed. Next: the brief.

## Result
