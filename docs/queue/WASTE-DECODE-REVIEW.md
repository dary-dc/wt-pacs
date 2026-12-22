state: started
started: 2026-12-22 16:23 UTC
heartbeat: 2026-12-22 16:28 UTC
by: TCPmNVYs
outputs: (none yet)

## Plan

Decided: whether WASTE-DECODE's page and counts hold, blind (§Reviews, measurement): ready, or fix rows.
1. Page before rows: the theory commit 181b3ea3e precedes the first rows commit (git log on claude/waste-decode and the ledger).
2. Rows are what the page says: fixtures, arms, rounds, seed, counters read from rows.jsonl / rows-indexed.jsonl.
3. Recompute the page's table from the raw rows independently (own script, not summary.py), compare every cell.
4. Claim inside fixtures: SwiftShader/headless/loopback, two DBT volumes; no time quoted as a phone's.
5. Each waste ratio > 1.2 checked against the code (client/paint/paint-worker.js, client/decode pool) at release-v0's tip; the fix rows' evidence lines checked against the page.
6. Counter check (mutation row) read; rerun the harness only if the container can (else named).
Output: docs/queue/WASTE-DECODE-REVIEW/findings.md on the ledger; ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-22 16:28 UTC: 16:50 rows recomputed independently (all cells match), page before rows checked, code read; found: dbts_b1's harness waits read a stale progress and its fill read short at the counters (4 of 6). Next: findings.md, append FILL-STOPS-SHORT + review rows, done.
2026-12-22 16:23 UTC: claimed. Next: the brief.

## Result
