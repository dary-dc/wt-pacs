state: done
started: 2026-12-26 21:28 UTC
heartbeat: 2026-12-26 21:47 UTC
by: 9TDw1dFA
outputs: findings on claude/work-ledger 2ac4c6b61; reviewed claude/exact-writes-bounded a09efc571, PR #1026; not merged

## Resume

2026-12-26 21:36 UTC: probe: fix passes 3/3, bf428ac6f fails at 9 and at 64; 13 exact tests pass; planner probe shows out-of-range asks >= exact_from held without bound (10000 of 10000) without exact room. Next: three mutants in /tmp/wt-fix (touch sources: shared target dir trap), then findings
2026-12-26 21:29 UTC: 2026-12-26 21:40 UTC: claimed, diff bf428ac6f..a09efc571 read; suspect: out-of-range asks >= exact_from held without bound while no exact room. Next: build in /tmp/wt-fix, probe on fix and bf428ac6f, three mutants, order test, the unbounded-hold test
2026-12-26 21:28 UTC: claimed. Next: the brief.

## Result

Not ready to merge: B1. Reviewed blind `claude/exact-writes-bounded` `a09efc571` (PR #1026, draft, into `claude/release-gather-13`); findings, probe and mutants in `docs/queue/EXACT-WRITES-BOUNDED-FIX-REVIEW/`.
Measured (this container, `cargo test --release` library tests, loopback QUIC through the tests' relay dropping the server's datagrams, the 8-entry paired fixture; behaviour only): the probe passes 3 of 3 on the fix and fails on `bf428ac6f` at 9 and at 64 exact asks. Three mutants of the brief each fail their test: bound removed, the `acks.len()` form, the wait back in `send`. An order mutant (exact asks pushed to the front) fails the planner's order test. 13 exact tests and 202 library tests pass.
B1 (read, then measured with a planner probe): `is_exact` has no upper bound and exact asks no longer count toward `ASKS_AHEAD`. So while the exact band has no room, asks for frames past the series' end are read and held without bound: 10 000 of 10 000 held on the fix. The same probe passes on `bf428ac6f`. m1: one stale comment in `link.rs` `send`.
EXACT-WRITES-BOUNDED-FIX-2 (`is_exact` also needs `f < frames`) and its review are appended. Gate not run (the review ends in fix rows). CI did not run. Line doc not touched (the branch is the author's).
In plain words: the fix rightly lets ordinary asks pass waiting lossless ones. But while those wait, the server now keeps every lossless-looking ask it gets, even for frames that do not exist, so a misbehaving app could make it hold an endless list. The next fix counts only real lossless frames as held.
