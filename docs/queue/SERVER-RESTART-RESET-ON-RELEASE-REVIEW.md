state: started
started: 2026-12-26 13:27 UTC
heartbeat: 2026-12-26 13:31 UTC
by: YRsSVwmX
outputs: (none yet)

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
