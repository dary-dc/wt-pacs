state: done
started: 2026-12-23 21:24 UTC
heartbeat: 2026-12-23 21:30 UTC
by: DGJDARx7
outputs: docs/queue/PR-STOP-ON-LEAVE-TRIAL-REVIEW/findings.md at 19a3bfceb; PR 780 not merged

## Plan

Blind review of PR 780 (`claude/pr-stop-on-leave` ca1304563) by §Reviews. Measurement: (1) page 9894f4fbd pushed before
the first counted row (commit times, rows' first timestamp); (2) rows are what the page says (arms, cells, forms, seeded
interleave, rounds); (3) recompute J1 medians, CIs, bytes-for-nothing, the rule's verdict from count-1223.jsonl with my
own script, not rule.py; (4) claims inside fixtures (one container, headless Chromium, relay, dbts_b1); (5) no arm below
its best (PR's tree and settings same as PRS bar the key). Code: rerun the client tests, redo the mutants by hand,
diff outside the brief, simpler form. Ends "ready to merge: claude/pr-stop-on-leave, <commit>" or fix rows + review.

## Resume

2026-12-23 21:29 UTC: 2026-12-23 21:50 UTC: rows recomputed (all hold), page pre-registered before the count, 18 mutants redone (3 survive), B1 shown by a probe test (a pressed slice not re-asked on return while the other's re-ask is in flight); next: CI of PR 780, findings, fix rows
2026-12-23 21:24 UTC: claimed. Next: the brief.

## Result

Done, one blocker for its fix row: PR 780, `claude/pr-stop-on-leave` `ca1304563`, not ready to merge; findings in `docs/queue/PR-STOP-ON-LEAVE-TRIAL-REVIEW/findings.md`.
The measurement holds. The page (`9894f4fbd`, 19:43 UTC) was pushed before the first counted row (19:57) and its pre-registered sections were not changed afterwards. The 576 rows match the page: 8 void, balanced orders. Every Δ, interval and verdict was recomputed with an independent script and matches. PR and PRS differ only by the key.
B1, in the proposed code: under stopOnLeave, a reader who returns to a slice they pressed, while the slice they leave is itself being asked again, never gets the exact frame for it. A probe test at the tip shows it. The counted visits never take this path.
M1: the "never asked while only near" guard has no test that kills its mutant. Minors: m1, a consumer test gap; m2, a line that does nothing; m3 and m4, how the page states bytes (LOSS is put against DEEP18's 2.16 MB; XJ's savings are given in MB alone). Mutants: 15 of 18 killed.
Tests, the TS pin, tsc and the comment budget pass. scripts/gate.sh stops at the missing WASM client, the same as in the trial. No CI run exists on ca1304563.
PR-STOP-ON-LEAVE-TRIAL-FIX and its review are appended (the fix is one line in #left plus three tests; no rerun, by reading).
For the owner: the measured gain stands. What fails is the cancel's code, on a back-and-forth the trial never ran, and it is fixed before anyone has to choose.
