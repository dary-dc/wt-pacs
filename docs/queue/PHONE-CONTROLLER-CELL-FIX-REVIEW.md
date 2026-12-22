state: done
started: 2026-12-22 18:22 UTC
heartbeat: 2026-12-22 18:25 UTC
by: 4kvWi4ij
outputs: ready to merge: claude/phone-controller-cell cd5b6c9e8, PR 653; findings ledger 4b74d43ab

## Resume

2026-12-22 18:22 UTC: 18:35 UTC: claimed; reading cd5b6c9e8 and page 3d48a6e8f. Next: tests, mutants, recompute delta and tie figures, findings in docs/queue/PHONE-CONTROLLER-CELL-FIX-REVIEW/findings.md
2026-12-22 18:22 UTC: claimed. Next: the brief.

## Result

Done. Ready to merge: `claude/phone-controller-cell`, `cd5b6c9e8` (PR 653, draft). Not merged, as the brief says. No blocker. Details: `docs/queue/PHONE-CONTROLLER-CELL-FIX-REVIEW/findings.md`.
B1 closed. §Sitting C's rule at ledger `3d48a6e8f` was pushed before any row; no cell C row exists. It bounds F and J at a median 1 + δ, δ = 0.05, on both links.
B1's figures, recomputed (derived): δ's reason, from `rows.py` over `4e492c92` (log σ 0.119 tether, 0.099 Wi-Fi). The tie figures, from 200 000 simulated sittings; each page figure matches.
B2 closed: `across_switch()` splits at `issued`, and its new test fails when the split is put back at `s`.
m1–m4 closed. Each was traced; m3's `--offset` was also run end to end on a synthetic session.
Mutants: 16 redone, 13 killed. Survivors:
* n1: no test sees `--offset` dropped between the command and `sent()`. The code is right; this is a test gap only, for the next row that touches `controllers.py`.
* n2: the `<=` boundary, which never arises.
Tests: controllers_test 9 OK; viewer_cells_test 49 OK; phone_test ok; comment budget ok.
Gate --quick --no-browser stops at its WASM prerequisite (no wasm32 target here; `gate.log`). No CI run: the branch is not `claude/release-*`.
Fixtures: synthetic rows, and 2026-11-11's raw rows (one phone, series `dbts_b1-q8-g8`) for δ only. Nothing ran on a phone or the lab host.
For the owner: "not slower" now means not slower than about 5 % at the median, about what twelve tries can see. A truly 5 %-slower setting passes all four checks about once in sixteen evenings. A stricter promise needs more tries, not a stricter rule.
