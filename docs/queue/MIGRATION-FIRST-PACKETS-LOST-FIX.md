state: done
started: 2026-12-31 20:31 UTC
heartbeat: 2026-12-31 20:44 UTC
by: 9kuzdHyy
outputs: claude/migration-what-decides-it, 901b19d2b4, PR 1105

## Resume

2026-12-31 20:43 UTC: All steps pushed (95584ec38c code+mutants, 70f1e4cf53 100 runs, 252a88f297 rerun, 901b19d2b4 docs). Next: gate --quick --no-browser, then ledger.py done with the result.
2026-12-31 20:38 UTC: lost-keep-alive 100/100 pass pushed (rows/...-keep-alive-100.txt). Next: the five cases 5 each side by side (lab/migration/run.sh lost-writes lost-padded lost-keep-alive lost-owed-ack writes-slowly, lost-owed-ack again until 5 moved), then §8/README m1-m8.
2026-12-31 20:36 UTC: B1+B2 code pushed at 95584ec38c (both mutants fail, rows/2026-12-31-first-packets-lost-fix-mutants.txt). Next: lost-keep-alive in rounds of 20 (RUNS=20 lab/migration/run.sh lost-keep-alive) until a FAIL or 100 pass, then the five cases 5 each, then §8/README.
2026-12-31 20:32 UTC: Claimed; branch claude/migration-what-decides-it at c3d531cf2e, nothing pushed yet. Next: B2 (count quinn's two log lines with a tracing-subscriber layer in lab/migration/src/main.rs), B1 (run.sh verdict for lost-owed-ack), then reruns, then §8/README wording.
2026-12-31 20:31 UTC: claimed. Next: the brief.

## Result

Done on `claude/migration-what-decides-it` (PR 1105 updated): 95584ec38c, 70f1e4cf53, 252a88f297, 901b19d2b4. `lab/migration/` and `docs/` only.
B1: `run.sh` fails a `stayed` `lost-owed-ack` run whose hold counted a client packet arriving on `lte`, and a batch with none moved. Review's M4 now fails (3 of 5 runs and the batch). Raw: `rows/2026-12-31-first-packets-lost-fix-mutants.txt`.
B2: a `tracing-subscriber` 0.3.23 layer counts quinn-proto's "migration initiated" (`:3064`) and "path validation failed" (`:1223`). `given_up` and `new_address` are asserted from those counts, and the tick timeline is kept as the times. Log mutant: 6 of 6 fail.
lost-keep-alive: 100 of 100 pass, each logging 1 give-up, and the tick saw every return. The review's failure did not come back, so which reading it was is still not shown (*measured*, 100 runs).
Rerun: 25 side by side, all pass; lost-owed-ack 7 of 10 cuts moved first, 7 of 7 as predicted. Fixture: one cloud container, 4 CPUs, Linux 6.18, veth, no delay, debug build, quinn-proto 0.11.19.
Lines changed in §8: the intro (m7); "How a move is undone" items 1–2 (m1, m2, m3); the fixture paragraph (B2, m8); the results table (a rerun column; m5); "The drop, counted" (m3, m6); "What the prediction missed" (2)–(4) (m4, m5, B2); the mutants line; option-table rows 1–4; and the owner paragraph's 2.1–6.0 s and 13 of 13.
README: the third-table intro and two rows of the asserted table; the results table replaced by a pointer. `docs/lines/app.md` updated.
Corrected figures: the keep-alive moves again 0.02–1.50 s after the return, spread evenly over one interval (it was "the next doubled probe"). The 15 s PING bound is now *derived* as ≈ 33 s, not run (it was ≈ 19.4 s); it reaches the 30 s idle limit.
Gate: stops at its prerequisites here (no WASM build, nothing installed). Line-doc sizes on the tree merged with release-v0 are within 12 288 and the comment budget is ok. CI's run on PR 1105 is the gate.
For the owner: the test now reads quinn's own record of each move and give-up instead of sampling every 10 ms, so the one flaky check cannot recur. The conclusion is unchanged: a client that keeps sending keeps its connection, and one that sends nothing loses it (13 of 13).
The rerun did move one figure the wrong way. With a 15 s keep-alive and a lost first flight, the wait could reach about 33 s (*derived*), not 19 s. That is enough to hit the 30 s idle limit, so it is worth weighing when the keep-alive is decided.
