state: started
started: 2026-12-24 07:51 UTC
heartbeat: 2026-12-24 08:31 UTC
by: JYD23qdH
outputs: (none yet)

## Resume

2026-12-24 08:31 UTC: 49d5e43e4 pushed also to claude/release-native-shared-switch-parts, gate run 51546000197 running; local gate stops at prerequisites (no WASM pkg in this container); fix rows appended at 32d00f05a. Next: read the CI run, ledger done.
2026-12-24 08:29 UTC: Fix 223527ed5, page §7.1 + line doc 49d5e43e4 pushed; raw rows at work-ledger 280ea4fad (before 9/36, after 0/36). Next: scratch merge onto claude/native-nearby-depth for line-doc size, gate --quick --no-browser, append SWITCH-CLIENT-LOADED-SILENCE + review rows, done.
2026-12-24 08:14 UTC: Fix pushed at 223527ed5. Running 18 interleaved rounds (seed 20261224), each before/after alone then both paired, scratchpad runs.py -> reask-runs.tsv; 8 rounds done. Next: commit the tsv to docs/queue/SWITCH-CLIENT-REASK-FLAKE/, counts into shared-switch-parts.md §7, line doc, done.
2026-12-24 08:04 UTC: Cause found and fixed at 223527ed5: held_relay's down task ended on ECONNREFUSED when the first Initial reached the server before it listened; conn=0's handshake timed out at 30 s (reproduced: server delayed 50 ms fails 1/1 with 'run: handshake: timed out'; fixed passes 3/3; mutants M1-M3 fail). Next: 18 whole-suite runs before (14cbe3380) and after interleaved, counts into docs/native/evidence/shared-switch-parts.md §7, line doc, done.
2026-12-24 07:54 UTC: Reproducing at 14cbe3380 (claude/native-shared-switch-parts): cd lab && cargo test -p switch-client --no-run, then run the test binary in a loop; 0 of 6 whole-suite runs failed so far. Next: catch a failure's output, find the cause in held_relay or the dial.
2026-12-24 07:51 UTC: claimed. Next: the brief.

## Result
