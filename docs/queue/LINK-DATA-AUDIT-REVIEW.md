state: done
started: 2026-12-31 18:53 UTC
heartbeat: 2026-12-31 18:59 UTC
by: Hbxq4xFS
outputs: ledger docs/queue/LINK-DATA-AUDIT-REVIEW/findings.md c72d907734; reviewed PR 1106 at eb56ede9d5; no branch, nothing merged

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

Holds. Blind review of LINK-DATA-AUDIT (ledger page 33d80f4e69; PR 1106, claude/link-data-audit eb56ede9d5 into claude/release-v0). No blocker, no fix row; four minors for the row that gathers minors. Nothing merged.
Checked: both 2026 Q3 parquets refetched, SHA-256 as pinned; joint.py, wneeded.py, cond.py rerun on them give outputs byte-identical to the pushed out-*.txt; every figure of the page and of the PR's §Audited traced to a row or recomputed (the W table's 24 cells, the cover ranges, the queues, 2.7 % vs 1 %, 186 and 90 Mbit/s caps); every quote re-found verbatim (Ookla README and guide, M-Lab blog 2019-03-26, MacMillan et al., Ray et al.); M-Lab 2025/2026 404 confirmed; CI green on eb56ede9d5.
m1: the single-test "30 % / 19 % under 20 Mbit/s" is in no pushed row (recomputed: 0.299, 0.189; right).
m2: page §5's "no W <= 8 MiB fills 90 % of Wi-Fi links" for a far server is false at +100 ms for the world (91.4 %) and Europe (91.3 %); true for the US and Spain. No decision rests on it.
m3: the ~0.8-1.0x one-flow correction comes from lab runs with BBR at both ends, no loss, ~10 s tests; it holds for the server's default (bbr), not for Cubic on a lossy radio; §Audited should say so.
m4: four places quote a corrected figure and are not in §5's list (which says docs/client carries none): what-a-view-asks-for.md:97, adr/asking-policy.md:97, transport-conclusions.md:24 and :1020. None moves a decision.
Fixtures: Ookla open tiles 2026 Q3 (tile means, phone apps, near server, many connections), M-Lab stats API 2024; nothing timed anywhere. Findings: docs/queue/LINK-DATA-AUDIT-REVIEW/findings.md (c72d907734).
For the owner: the audit is sound; its data, numbers and quotes check out, and its conclusions follow. Four small tidy-ups, none changing a decision.
