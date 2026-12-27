state: done
started: 2026-12-27 20:43 UTC
heartbeat: 2026-12-27 21:24 UTC
by: cuGJGw2y
outputs: claude/route-a-app-shared-memory-review 0fca1279f, run 52169332201, findings.md; fix rows appended; no PR

## Resume

2026-12-27 21:23 UTC: 2026-12-27 21:23 UTC: run 52169332201 rows at 2336ade792 on the review branch: rerun 14/14 proved, mutants 0/4; probe-port 12 notes, app alive; probe-session the app dies (IllegalStateException, Carrier.kt:22) both arms; fallback mutant: app dies (SAB to a non-isolated frame); next: findings.md, fix rows, draft PR, done
2026-12-27 21:16 UTC: 2026-12-27 21:50 UTC: run 52169332201 in its fallback-mutant step; next: rows, findings, fix rows
2026-12-27 20:59 UTC: 2026-12-27 21:33 UTC: run 52169332201 at e4d0d3038 running; hold ratio 1.76, fills 1.02-1.18, rubbish 10-20 MB recomputed from rows, agree; next: read its rows (gh api artifacts), findings.md, fix rows
2026-12-27 20:48 UTC: 2026-12-27 21:20 UTC: probes registered (work-ledger 9e4388f97, findings.md); e4d0d3038 pushed on claude/route-a-app-shared-memory-review: rerun + probes + fallback mutant workflow app-links-whole-app-review.yml; unit mutant redone (give_back's whole check: test fails); rows recomputed: carried.py agrees with the table; no port: note in any rubbish visit (port rubbish never reached the app); next: read the run's rows, findings, fix rows
2026-12-27 20:45 UTC: 2026-12-27 21:00 UTC: claimed; review branch claude/route-a-app-shared-memory-review at bdd11dd8e; code read (carrier, MainActivity, Lab); found by source: Carrier.onMessage reads message.data unguarded on a session port, androidx.webkit getData throws IllegalStateException for a buffer: probe to run; next: review workflow copy on this branch running the protocol + a session-port rubbish probe
2026-12-27 20:43 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: fix rows appended (ROUTE-A-APP-SHARED-MEMORY-FIX and its review). Blind review of `claude/route-a-app-shared-memory` `bdd11dd8e` (PR 1076); findings: `docs/queue/ROUTE-A-APP-SHARED-MEMORY-REVIEW/findings.md`.
Rerun from the branch, run 52169332201 (API 36 emulator, WebView 133 and 162, `dbts_a1`, behaviour only; rows on `claude/route-a-app-shared-memory-review` `2336ade79`): each arm proved 14 of 14, mutants 0 of 4, fills exact; the fallback's three conditions each gave the port; the memory full exact, 1.76 bytes sent per byte needed. The three counted runs' rows recomputed as written. The unit test's mutant redone: it fails.
B1: in all eight rubbish visits no malformed port message reached the app (0 notes): by then the page's worker holds the port. Posted before that, 12 of 12 were noted and the app stayed alive (probe, both arms).
B2: one buffer posted on a session's port kills the app (`Carrier.onMessage` reads `data` unguarded; IllegalStateException, both arms, measured).
B3: without the isolation check the app dies (WebView refuses the shared memory to a page that is not isolated), not the "null ring" `page-kept-whole.md` §1 predicts.
M1: the held visit's 1.76 has no action. Five minors in the findings.
Probes and rows were pushed before the run (work-ledger 9e4388f97). Gate: comment budget ok; the full gate not run here (the review branch is not for merging); CI's gate did not run.
In plain words: the app works over every link and its safety checks are real, but one rubbish test never reached the app. A page can still crash it with a single message of the wrong kind. The fix is a one-line check, queued with its review.
