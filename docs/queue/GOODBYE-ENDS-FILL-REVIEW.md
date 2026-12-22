state: done
started: 2026-12-22 16:14 UTC
heartbeat: 2026-12-22 16:44 UTC
by: kFp1oCGv
outputs: docs/queue/GOODBYE-ENDS-FILL-REVIEW/findings.md at bec9066d0; reviewed claude/goodbye-ends-fill 8e83df669, PR 629

## Plan

Decided: whether PR 629 (`claude/goodbye-ends-fill` `8e83df669`) is ready to merge. Checked, in order:
(1) code: the diff against the brief's option (a); the simpler form looked for; both clients and the lab tools grepped for a
FIN or Close sent while still wanting a fill (the brief's rule-out), with the S22 test's change read against it; nothing
outside the brief changed. (2) tests rerun, each new test mutated again (the line reverted, and a second mutant), on this
container. (3) measurement: page commit `1f945b65f` precedes the first counted row's commit; the rows are what the page says
(arms, order, cells, rounds); P1/P2 and the 0–61 recomputed from `rows.jsonl`; claims inside the fixtures; neither arm below
its best (same build profile). Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-22 16:31 UTC: Done: server tests green at 8e83df669 (172+13), M1 revert fails 2 tests 2/2, M2 (reader not stopped) fails the loop test 2/2, perf counts 9 as baseline, gate stops at prerequisites. Rows carry no binary id, so arms unverifiable from rows: rebuilding parent 822bfd511 and fix with lab-levers in /tmp/claude-0/t-p and /tmp/claude-0/t-f, then 2 interleaved rounds with docs/queue/GOODBYE-ENDS-FILL/run.mjs over claude/waste-disk b11678b9c (worktree /tmp/claude-0/wt-disk)
2026-12-22 16:17 UTC: 16:30 UTC: page 1f945b65f before rows 7ce597a47; 48 rows in lab/order.mjs order; table, P1/P2, ratios recomputed equal; no client or lab tool finishes control while wanting a fill. Next: cargo test in /tmp/wt-rev/server (worktree of 8e83df669), mutate both new tests
2026-12-22 16:14 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. Blind review of PR 629 (`claude/goodbye-ends-fill` `8e83df669`): no blocker. Ready to merge: `claude/goodbye-ends-fill`, `8e83df669`.
Code: the brief's option (a), the simpler one; nothing outside the brief; no client or lab tool finishes its control stream while wanting a fill.
Tests rerun (172 + 13 server tests, release; perf counts 9 as baseline); mutants: the line reverted fails both new tests 2/2, the reader not stopped fails the loop test 2/2.
Measurement: page `1f945b65f` before rows `7ce597a47`; 48 rows in `lab/order.mjs` order; table, P1, P2 and ratios recompute exactly.
The rows name no binary, so the arms were rebuilt here (they differ) and 2 rounds rerun (`recheck.md`, pushed first): the fix still reads up to 44 frames after close(); outcome B recurs.
Fixtures: synthetic s164k/s2500k, one 4-vCPU container, loopback, WebSocket, counts not time; recheck 2 rounds only.
Gate: `scripts/gate.sh --quick --no-browser` stops at prerequisites (no WASM pkg here); CI's gate does not run on this branch.
n1, n2 minor, no action (neither costs a reader, the server or the network): `docs/queue/GOODBYE-ENDS-FILL-REVIEW/findings.md`.
In plain words: the change is correct, small and tested, and the worker's numbers hold, including the part that says it
saves nothing yet on the WebSocket; the delay before the server hears a goodbye is WEBSOCKET-CLOSE-LAG's. No owner decision beyond the merge.
