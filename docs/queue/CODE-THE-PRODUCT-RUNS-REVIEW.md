state: done
started: 2026-12-25 03:27 UTC
heartbeat: 2026-12-25 03:44 UTC
by: cRuw7sFa
outputs: docs/queue/CODE-THE-PRODUCT-RUNS-REVIEW/findings.md on claude/work-ledger; fix rows CODE-THE-PRODUCT-RUNS-FIX(-REVIEW); PR 858 not merged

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

done 12-25: PR 858 (`claude/code-the-product-runs` b1caadc78) not ready to merge: two blockers, fix rows appended. Findings: `docs/queue/CODE-THE-PRODUCT-RUNS-REVIEW/findings.md`, repro in `repro/`.
Holds (rerun): pre-registered at 248a88af1 before the raw rows; the server's 2 175 / 1 341 / 834 and the 322 lab-arm lines recompute; the tool's test and both mutants; the guard red on an empty owners file.
B1 (measured): the page's line counts take lines of never-run functions as run, when a coverage take lands during an `await` (`cache.js` 91/91 with `read` never run). On my rerun the fix moves the total down by about 1 point, and some files by far more (`viewer.js` 429 → 380). The list of never-run functions is unaffected.
B2 (measured): the guard finds every owned flag in `scripts/settings-owners.txt` itself, so it never checks an owner. A row that does not exist passes.
M1: the default deploy's WebSocket behind the proxy is counted as error handling; the visit ran the host form only. M2: the guard misses `WTPACS_READ_PATH`, `cfg.networkChange`, and `readMin` (counted as set by `readMin: undefined`). M3: the BYOB reader (`readMin`) is a second way the page never lists. M4: `--advise-tile-names`'s owner SIMPLIFY-NOW no longer removes it, and no row runs PR 648's owed run. m1–m4 in the findings.
Fixtures: one container, headless Chromium (SwiftShader), the grey-16 contract frame ×3, the ts client only. The gate stopped at its prerequisites (no WASM client); the steps the PR touches were run by hand; links red on the same 3 as release-v0; CI did not run. No line doc changed: the output branch is not this row's.
Appended: CODE-THE-PRODUCT-RUNS-FIX and its review. CODE-NOT-RUN-IS-TESTED now also waits on the fix.
For the owner, plainly: the study's conclusion likely stands, since most of the code is one way of doing each thing. Two of its tools are wrong in ways that hide what it looks for. The page tool counts some never-run lines as run. The new gate check never asks who owns a setting, so it cannot turn red when that task ends. Both are small fixes, queued.
Owner decision: queue PR 648's disk-readers run (M4) so `--advise-tile-names` has an owner; the held rows LAB-FLAGS-OWNED and UNCALLED-CODE still wait on your yes.
