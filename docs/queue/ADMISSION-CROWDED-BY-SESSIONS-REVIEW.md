state: done
started: 2026-12-26 21:00 UTC
heartbeat: 2026-12-26 21:31 UTC
by: XDyFjRrT
outputs: docs/queue/ADMISSION-CROWDED-BY-SESSIONS-REVIEW/ (findings, probe, mutants); fix rows ADMISSION-CROWDED-BY-SESSIONS-FIX and -FIX-REVIEW

## Resume

2026-12-26 21:29 UTC: fix rows drafted in /tmp/wt-ledger (not pushed); server steps rerunning to scratchpad server-steps.log (first log lost to a rebase); next: copy log, push rows, done blocked-free with fix rows
2026-12-26 21:22 UTC: findings pushed (B1: Drop's give-back of established untested, M7 survives; m1-m3); next: server suite by hand (server-steps.log), then append FIX and FIX-REVIEW rows, done
2026-12-26 21:21 UTC: mutants M1-M8 done: M3 (raw QUIC mark), M7 (Drop keeps established) and M8 (guard) survive; probe test kills M7, passes on d9cc37c2d; next: gate --quick --no-browser in /tmp/claude-0/rv, findings, fix rows
2026-12-26 21:04 UTC: both tests rerun 3/3 green on d9cc37c2d, 8 admission unit tests green; next: mutants M1-M8 (scratchpad mutants.sh) in /tmp/claude-0/rv
2026-12-26 21:01 UTC: reading d9cc37c2d against 98d3f47c7 in /tmp/claude-0/rv; next: cargo test admission tests, then mutants
2026-12-26 21:01 UTC: claimed; reading d9cc37c2d against 98d3f47c7; next: cargo test admission tests, mutants
2026-12-26 21:00 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: one blocker on `claude/admission-crowded-by-sessions` `d9cc37c2d` (PR 1029), the code is right but one part of it is untested: `docs/queue/ADMISSION-CROWDED-BY-SESSIONS-REVIEW/findings.md`.
* Rerun (loopback server tests, one container, *not measured*): 8 admission unit tests green; both server tests 3/3 green; `crowded()` unchanged in code.
* Mutants redone (`mutants.log`): crowded on established (4 tests fail), admit on every place (2), no mark after CONNECT (1), no mark at either WebSocket admission (1 each). Survive: no mark after raw QUIC (m1, disclosed), the once-only guard (m2), and `Drop` not giving back `established` (B1).
* A place is given back on every path, read and probed: `probe.rs` (two origin refusals, two closes, then three from one address) passes on the fix and fails under the B1 mutant.
* m3: `crowded()`'s doc lost its `docs/WIRE.md` pointer.
* Gate stops at its prerequisite (no WASM client here); server steps by hand all green (`server-steps.log`). CI did not run.
* Appended: ADMISSION-CROWDED-BY-SESSIONS-FIX (tests only: the probe kept, m1 to m3) and its review, not before 12-27 00:15 (this file's pace rule).

For the owner, in plain words: the fix does what it says, and every way a session can end gives its place back. But if someone later broke that give-back, no test would notice, and the server would slowly go back to cutting off readers who share an address, this time for good. One short test closes that; it is queued for tonight.
