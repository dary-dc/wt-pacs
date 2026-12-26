state: started
started: 2026-12-26 14:14 UTC
heartbeat: 2026-12-26 14:16 UTC
by: jecX9kE6
outputs: (none yet)

## Plan

Blind (by: hVgLVLjK wrote the work; this session jecX9kE6). §Reviews for a measurement, on claude/server-refill-when-busy 3faff9b64:
1. Page before the first counted run: 8f75d4c4c (protocol) and the run-2 amendment (d37f0185e) both older than the CI runs' head commits.
2. Rows are what the page says: arms, N, links, interleaving seed, 96 visits; recompute summary.txt from rows.jsonl with summary.py and by hand.
3. Theory recomputed: budget.py's table, the ratios quoted (0.89-1.78) against the ADR's figures.
4. Claim inside fixtures: one runner, 2 cores, no device miss, no quota, no loss; the edge named.
5. Each arm at its best; lab code (client, run.sh, summary rule test, its mutant) read; nothing in server/ changed.
6. Result: findings file docs/queue/SERVER-REFILL-WHEN-BUSY-REVIEW/findings.md; blockers append fix rows; else "ready to merge: branch, commit".

## Resume

2026-12-26 14:16 UTC: 2026-12-26 14:35 UTC: read page, rows (= CI artifacts of both runs), summary.py rerun (same), budget.py (same), quinn-proto quotes verified, rule test passes. Next: svg, mutant of the rule test, findings.md, fix row.
2026-12-26 14:14 UTC: claimed. Next: the brief.

## Result
