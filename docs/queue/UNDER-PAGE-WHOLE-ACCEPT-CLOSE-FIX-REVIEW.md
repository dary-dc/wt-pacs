state: done
started: 2026-12-26 14:40 UTC
heartbeat: 2026-12-26 15:34 UTC
by: QAiFHg4o
outputs: claude/under-page-whole-accept-close-fix-review, a054ddf63; findings ab01ada99

## Resume

2026-12-26 15:14 UTC: still waiting on CI 51962756761 (The visits); next: artifact, recheck, rows to the review branch, result
2026-12-26 14:54 UTC: waiting on CI 51962756761 at 61f014bff (findings pushed ef1ac98c2); next: artifact, recheck, rows to the review branch, result
2026-12-26 14:44 UTC: findings by reading and rows pushed (docs/queue/UNDER-PAGE-WHOLE-ACCEPT-CLOSE-FIX-REVIEW/findings.md), no blocker so far; next: CI 51962756761 at 61f014bff ends, download artifact (gh api runs/51962756761/artifacts), run scratch refused_check + verdict states, commit rows to the review branch under docs/native/evidence/under-page-whole/android-accept-close-review-51962756761-61f014bff/, result
2026-12-26 14:42 UTC: 14:50 UTC: rerun branch claude/under-page-whole-accept-close-fix-review 61f014bff (workflow copy at bc057cb25), CI running; next: read code/rows/doc while it runs, then gh api the run's artifact, recompute verdict, findings
2026-12-26 14:40 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/under-page-whole-accept-close`, `bc057cb25` (PR 995, into `claude/under-page-whole-fix-3`); not merged. Findings: `docs/queue/UNDER-PAGE-WHOLE-ACCEPT-CLOSE-FIX-REVIEW/findings.md`.
By reading: every end of a session that landed nothing waits 1 s before its next dial (view: a failed dial, a failed ask, an errored or ended stream, a stream that only refused; exact series the same). Only a network change dials again at once, the exception the brief names. Option (1) was built and nothing simpler was found. The visit uses the product's server (`serve_raw`'s close after the accept).
Protocol pushed at `0d3521e92`, before the counted run. Recomputing from the row's rows gives the committed verdict.
Mutants rerun (*measured*, behaviour only; one Android 36 emulator on a standard Linux runner, loopback servers, the 56-frame series, 3 rounds; a runner's times, not a phone's): CI 51962756761 at `61f014bff`. Rows are on `claude/under-page-whole-accept-close-fix-review` `a054ddf63`.
`refused` passed 3 of 3, with 10 dials in 10 s about 1.005 s apart. `wait-on-writes` was killed again (1 770 dials).
`dial-awaited` survived this time (longest step 1.0 s). It is killed only by chance, which the dial-aside branch's later fix (`4c51f7292`) closes, and that fix is not under this chain yet. This is not this change's doing.
Minors m1 to m4: the mutant's gaps misquoted (median 4.6 ms, up to 95, not "2–10"); a lossless press after a failed exact dial now waits 1 s, which the evidence does not say; `cargo check` cannot run here; and merging onto the dial-aside tip conflicts in `verdict.py` and `whole.sh` (mechanical).
Gate: comment budget ok, line doc 12 252 bytes. `scripts/gate.sh` was not run: the WASM and native prerequisites are not built here. CI's gate did not run (no PR into `claude/release-v0`).
For the owner: the fix works. Against a server that hangs up at once, the app now calls back once a second, not hundreds of times. Two runs show it, and the old behaviour, put back on purpose, is caught both times.
