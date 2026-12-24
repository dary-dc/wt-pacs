# SWITCH-CLIENT-REASK-FLAKE-REVIEW, 2026-12-24

Blind review of `claude/native-shared-switch-parts` at `49d5e43e4` (fix `223527ed5`) against base `14cbe3380`; PR 788.
One cloud container, 4 CPUs, debug build of `cargo test -p switch-client`; loopback only, no radio, no phone.

## What changed (git diff 14cbe3380..49d5e43e4)

`lab/switch-client/src/run.rs`: the test fixture `held_relay` only (its down task loops past a failed read; one doc
line). `docs/native/evidence/shared-switch-parts.md` §7.1 and `docs/lines/native.md`. Nothing else. A later commit on
the branch, `778ede970`, is SWITCH-CLIENT-SLOW-LINK-DROPS's and is not reviewed here.

## The cause (*measured*)

The server's start delayed 50 ms in `serve` (`delay.py`), the test run alone (`cause.txt`): base failed 3 of 3,
"run: handshake" at 30.01 s; the fix passed 3 of 3 in 3.00 s. With the delay and the base relay printing its down
task's error (`mut.py errprint`): `DOWN ERR Os { code: 111, kind: ConnectionRefused }`, then the same timeout.
So the first connection's handshake dies because the relay stops relaying after a refusal: the cause as stated.

## Mutants (*measured*, `mutants.txt`, each twice, all fail)

M1 make-before-break off: "0 asks on conn=0 during the dial". M2 the dial awaited in the loop: the same.
M3 the relay holding nothing: "dial 10400 open 16892" (open not 300 ms past the dial). The fix reverted: the cause run.

## Counts rerun (*measured*, `reask-rerun.tsv`, `runs.py`: the row's script, seed 20261226)

18 rounds, before `14cbe3380` and after `49d5e43e4` in a seeded order, alone then both at once. This test failed:
before 5 of 18 alone, 2 of 18 at once; after 0 of 18 and 0 of 18. With the row's rows: before 12 of 72, after 0 of 72.
Recomputed from `SWITCH-CLIENT-REASK-FLAKE/reask-runs.tsv`: §7.1's table and its other counts are right.

## Simpler form

Looked for: `serve` returning once the server listens would remove the race for every test, but needs a readiness
signal out of `series_server::run_server` (product code) for a lab fixture; the fix mirrors what `relay` already
does (its `select!` arm skips an `Err`). The task no longer ends on its own; it ends with the test's runtime.
No simpler form found.

## Findings

No blocker. m1 (minor, doc): §7.1 does not name `the_native_reconnect_is_answered_what_it_owed`, which failed only
paired, 2 of 18 before and 1 of 18 after in the row's own rows, 0 and 1 of 18 here. Unexplained and older than the fix;
given to SWITCH-CLIENT-LOADED-SILENCE's brief (`82143312f`) rather than a new row.

Checked also: CI gate run 51546000197 on `49d5e43e4` (`claude/release-native-shared-switch-parts`): parts, lab, product,
deploy all success. A scratch `--no-ff` merge onto `claude/native-nearby-depth` is clean and every line doc is under
12 288 bytes (largest 12 279). The local gate was not run (no WASM build here; the row's own log says the same).

ready to merge: claude/native-shared-switch-parts, 49d5e43e4
