state: done
started: 2026-12-27 05:58 UTC
heartbeat: 2026-12-27 06:02 UTC
by: VVKAvNw5
outputs: findings docs/queue/ANDROID-PAINT-PLACE-FIX-REVIEW/findings.md (ledger 3ede61c80f); PR 1062 ready to merge at 5bc451d8a0

## Resume

2026-12-27 06:01 UTC: 06:20: rows == artifact, order == seed, check/mutants/tests/comment budget green, line docs within size, fast-forward onto claude/android-paint-level. Running: bench rerun interleaved (seed 20261229, 4+4, parent tree at 250603db18), output in the session scratchpad. Next: gate --quick, findings.md, done.
2026-12-27 06:00 UTC: 06:12: fill recounted (fix 48/48 worst 0, parent 24/24 worst 1; rows == artifact; order == seed 20261228 == job log); check green locally (69x2 exact 0, fractional max 1); mutants redone (half-texel caught by 69). Next: bench rerun interleaved, parent tree at 250603db18 via lab/page-whole/rows/place-bench-20261227/bench.sh, then findings.
2026-12-27 05:58 UTC: Claimed 05:58. Reviewing PR 1062 claude/android-paint-place 5bc451d8a0 against claude/android-paint-level: recount fill read-backs from lab/page-whole/rows/place-52063176083, redo the half-texel mutant with client/paint/check.mjs, recompute bench from place-bench-20261227/bench.txt, then rerun bench interleaved. Findings to docs/queue/ANDROID-PAINT-PLACE-FIX-REVIEW/findings.md.
2026-12-27 05:58 UTC: claimed. Next: the brief.

## Result

No blocker. ready to merge: claude/android-paint-place, 5bc451d8a0 (PR 1062, into claude/android-paint-level; not merged, per the row).
Fill recounted from the committed rows (byte-identical to run 52063176083's artifact, visits in the seeded order): fix 48/48 read-backs worst 0, parent 24/24 worst 1; probe FETCH 0 wrong at all four geometries, 3/3.
Check redone here (SwiftShader): 69 exact cells x 2 DPRs all 0, fractional at most 1; the half-texel mutant caught by 69 exact cells; unit tests and comment budget green.
Bench rerun interleaved (seed 20261229, 4+4): about +0.5 ms a paint at 512², overlapping at 4096x3072; software renderer, no GPU time.
m1: client/paint/README says 54 exact cells, the check runs 69 (older wording; for the gathering row).
m2: the 512² cost passes the brief's noise clause for option (2); the page keeps (1) because (2) leaves fractional views 5 levels off on this emulator.
n1: gate not run here (wasm pkg and toolchain missing) nor in CI on this branch; owed on the line's PR into claude/release-v0.
Findings: docs/queue/ANDROID-PAINT-PLACE-FIX-REVIEW/findings.md (ledger 3ede61c80f).
For the owner: the fix makes the Android viewer's picture match its reference exactly at 1:1 on the emulator, at a small cost on a software renderer; whether a phone's GPU pays anything is still unmeasured.
