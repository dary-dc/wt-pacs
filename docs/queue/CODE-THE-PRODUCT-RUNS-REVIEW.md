state: started
started: 2026-12-25 03:27 UTC
heartbeat: 2026-12-25 03:41 UTC
by: cRuw7sFa
outputs: (none yet)

## Plan

Reviewing PR 858 at `claude/code-the-product-runs` b1caadc78, against its brief's plan (1)-(5) and §Reviews.
1. Pre-registration: 248a88af1 before every raw row's commit; the page's visits match what `visit.mjs` does.
2. Recompute: the server and page totals and the class lines from `docs/what-the-product-runs/*.tsv|json`.
3. Attack each "never run": the unrun page functions and server regions read against a reader's real path (the list page, a cold read, a resume), each a missed path or not.
4. Attack each "error handling": is any a second way under a polite name (the dual-stack fallback, the WebSocket behind a proxy, the store's pool).
5. Tools rerun: `browser-coverage.test.mjs` and its two mutants; the guard `scripts/unset_settings.sh` green, red on an unowned flag put back.
6. `scripts/settings-owners.txt:8`: `--advise-tile-names`'s owner (LEFTOVERS-CENSUS-FIX-REVIEW m4).
7. Nothing outside the brief changed; the simpler form looked for; gate on the branch.
Ends "ready to merge: branch, commit" or fix rows; findings in `docs/queue/CODE-THE-PRODUCT-RUNS-REVIEW/findings.md`.

## Resume

2026-12-25 03:41 UTC: 04:12 B2 found: guard self-matches settings-owners.txt (owner never checked; red on a dead owner once excluded). M: proxy path filed as error handling; WTPACS_READ_PATH env unguarded; advise-tile-names: no run row exists. Next: coverage test + mutants, gate steps by hand, findings.md, fix rows
2026-12-25 03:39 UTC: 03:58 B1 found and reproduced (docs/queue/CODE-THE-PRODUCT-RUNS-REVIEW/repro, notes.md): browser coverage counts unrun functions' lines after an await. Next: quantify on rerun visits (scratch), server classes attack, guard rerun+mutant, settings-owners:8, gate
2026-12-25 03:30 UTC: 03:45 plan pushed (ledger ca430aa8f); pre-registration holds (248a88af1 before raw rows); reading report.mjs: cache.js 91/91 lines run with read/remember never run (page-visit.json) = line counts inflated? next: find cause, rerun one check under coverage
2026-12-25 03:27 UTC: claimed. Next: the brief.

## Result
