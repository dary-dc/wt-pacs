state: done
started: 2026-12-26 13:27 UTC
heartbeat: 2026-12-26 13:34 UTC
by: YRsSVwmX
outputs: docs/queue/SERVER-RESTART-RESET-ON-RELEASE-REVIEW/findings.md on claude/work-ledger; PR 991 reviewed, not ready

## Plan

Decides: whether PR 991 (`claude/server-restart-reset`, `04b52f4dd`) is ready to merge into `claude/release-v0`.
Checks, in order: (1) the diff against `claude/release-v0`: only `endpoint_config_from`, its dependency, its test, the
lab harness and docs; nothing else of `adeaf2ea9`'s app branch. (2) The protocol commit `7e4d6690f` precedes the first
counted row. (3) Each end recomputed from the raw rows (rest step, fill-whole medians and ranges, 5 of 6). (4) The Rust
test rerun; the mutant (keys drawn per process) redone and seen to fail. (5) The claim inside the fixtures (loopback,
one browser, behaviour). (6) The simpler form looked for. (7) Gate on the merged tree as far as the container runs it.
Ends "ready to merge: branch, commit", or fix rows appended with their reviews.

## Resume

2026-12-26 13:31 UTC: 2026-12-26 13:50 UTC: restart test passes; mutants (EndpointConfig::default; reset key alone per process) both fail at 5 s; rows recomputed, all ends match (m1: restart up 6-10 ms, page says 5-10). Next: scripts/gate.sh --brief on 04b52f4dd in /tmp/wt-review, then result.
2026-12-26 13:28 UTC: 2026-12-26 13:35 UTC: plan pushed; diff read (server.rs function identical to adeaf2ea9; client/native change test-only). Running cargo test -p native-client a_restarted_server_resets in /tmp/wt-review (CARGO_TARGET_DIR=/tmp/wt-review-target). Next: mutant EndpointConfig::default, recompute rows, gate.
2026-12-26 13:27 UTC: claimed. Next: the brief.

## Result

Done, with blockers: PR 991 (`claude/server-restart-reset`, `04b52f4dd`) is not ready to merge. Findings: `docs/queue/SERVER-RESTART-RESET-ON-RELEASE-REVIEW/findings.md`.
B1: CI `gate (lab)` red (run 51949815080): `lab/Cargo.lock` lacks the `ring` edge the server gained; `--locked` refuses. Reproduced here.
B2: CI `gate (product)` red: the link check reads the verbatim rustdoc quote at `server-restart.md:18` as a path.
The PR said CI did not run; it ran, and `gate-passed` failed.
m1: the page says the restart was up 5–10 ms; the rows give 6–10.
As claimed: nothing of the app branch came along (`endpoint_config_from` identical to `adeaf2ea9`'s; the rest is the native client's test module). The restart test passes. Both mutants fail at 5 s: keys per process, and the reset key alone per process. Server and native-client tests are green.
Protocol `7e4d6690f` pushed 12:34:48, about a minute before the first counted kill. The seed-26 order reproduces. Every end recomputes from `rows.jsonl`: rest 423–525 vs 3473–3486 ms; fill medians 2972 vs 6032 ms.
Appended: SERVER-RESTART-RESET-ON-RELEASE-FIX (the lock line, the quote as code, m1) and its review.
Not run here: `scripts/gate.sh` (no wasm32 target; nothing installed).
For the owner: the fix itself and its measurement hold up. With it, a click after a server restart waits about half a second instead of 3.5 s. Two bookkeeping slips turned the PR's checks red: a lock file not updated, and a quoted line the link checker misreads. A small fix row is queued. After it and its review, PR 991 can go into the release.
