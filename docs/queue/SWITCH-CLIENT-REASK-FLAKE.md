state: done
started: 2026-12-24 07:51 UTC
heartbeat: 2026-12-24 08:48 UTC
by: JYD23qdH
outputs: claude/native-shared-switch-parts, 49d5e43e4, PR 788; gate run 51546000197

## Resume

2026-12-24 08:31 UTC: 49d5e43e4 pushed also to claude/release-native-shared-switch-parts, gate run 51546000197 running; local gate stops at prerequisites (no WASM pkg in this container); fix rows appended at 32d00f05a. Next: read the CI run, ledger done.
2026-12-24 08:29 UTC: Fix 223527ed5, page §7.1 + line doc 49d5e43e4 pushed; raw rows at work-ledger 280ea4fad (before 9/36, after 0/36). Next: scratch merge onto claude/native-nearby-depth for line-doc size, gate --quick --no-browser, append SWITCH-CLIENT-LOADED-SILENCE + review rows, done.
2026-12-24 08:14 UTC: Fix pushed at 223527ed5. Running 18 interleaved rounds (seed 20261224), each before/after alone then both paired, scratchpad runs.py -> reask-runs.tsv; 8 rounds done. Next: commit the tsv to docs/queue/SWITCH-CLIENT-REASK-FLAKE/, counts into shared-switch-parts.md §7, line doc, done.
2026-12-24 08:04 UTC: Cause found and fixed at 223527ed5: held_relay's down task ended on ECONNREFUSED when the first Initial reached the server before it listened; conn=0's handshake timed out at 30 s (reproduced: server delayed 50 ms fails 1/1 with 'run: handshake: timed out'; fixed passes 3/3; mutants M1-M3 fail). Next: 18 whole-suite runs before (14cbe3380) and after interleaved, counts into docs/native/evidence/shared-switch-parts.md §7, line doc, done.
2026-12-24 07:54 UTC: Reproducing at 14cbe3380 (claude/native-shared-switch-parts): cd lab && cargo test -p switch-client --no-run, then run the test binary in a loop; 0 of 6 whole-suite runs failed so far. Next: catch a failure's output, find the cause in held_relay or the dial.
2026-12-24 07:51 UTC: claimed. Next: the brief.

## Result

Done on `claude/native-shared-switch-parts` at `49d5e43e4` (PR 788, not merged): fix `223527ed5`, page `docs/native/evidence/shared-switch-parts.md` §7.1.
Cause: the test's fixture. The failing handshake was the first connection's, timing out at 30 s ("run: handshake: timed out"). `serve` returns before the server listens. The held relay forwarded the first Initial and the kernel answered port unreachable. The relay's task toward the client read that as an error and ended, so nothing reached the client again. The client is not changed.
Shown: with the server started 50 ms late, the test failed 1 of 1 before the fix and passed 3 of 3 after it. The fixed test fails under three mutants: make-before-break off, the dial awaited in the loop, and the relay holding nothing.
Measured: 18 whole-suite rounds per arm, interleaved by seed 20261224, alone and then both suites at once, on one 4-CPU cloud container (debug build). Before `14cbe3380` the test failed 3/18 alone and 6/18 at once. After the fix it failed 0/18 alone and 0/18 at once. Raw rows: `docs/queue/SWITCH-CLIENT-REASK-FLAKE/reask-runs.tsv` at `280ea4fad`.
Found: with both suites at once, `a_native_silence_dials_once_with_the_old_dropped` counted two silences in 9 of 18 rounds in each arm, and it is older than this fix. SWITCH-CLIENT-LOADED-SILENCE and its review are appended (`32d00f05a`).
Gate: `cargo test -p switch-client` stays out of `scripts/gate.sh` until that test holds under load.
CI's gate run 51546000197 on `49d5e43e4` (`claude/release-native-shared-switch-parts`) is green: parts, lab, product and deploy. The local gate stops at prerequisites because this container has no WASM build (`gate.log` at `0ead94027`).
For the owner: a lab test failed now and then because its own simulated network gave up when the test server started a moment late. The test's simulated network now keeps going, and the test no longer fails. The native client did not change. A second, unrelated test fails when the machine is busy, and a row to find out why is queued. No decision is asked of you.
