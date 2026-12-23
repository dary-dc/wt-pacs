state: done
started: 2026-12-23 02:22 UTC
heartbeat: 2026-12-23 02:59 UTC
by: bKPEXHMW
outputs: docs/queue/FLAKY-CHECKS-FIX-REVIEW/findings.md; ready to merge: claude/flaky-checks-fix 47e0cb773 (PR 699)

## Plan
Blind review of PR 699 (`claude/flaky-checks-fix` 47e0cb773 against `claude/release-gather-fixes` 4a4e1d1cd), by §Reviews.
1. Diff read: only the two server tests, a `#[cfg(test)]` watch in `link.rs`, `telemetry-check.mjs`'s wait, the line doc; nothing outside the brief.
2. Cause shown, not assumed: the README's load arms and the wtransport source it quotes, read at the pinned versions; the goodbye test's move to raw QUIC still runs the shared `Link::finish`.
3. No test weakened: old against new claims side by side; the new ask test fails on an ask at fill priority.
4. Counts redone: both trees' unit-test binaries built here, 40 whole-suite runs each, interleaved, new seed, failures counted (one container, 4 cores, debug).
5. Mutants redone: ask at fill priority; `Link::finish` without its ack wait; the watch's note removed; telemetry-check's old wait on the stand-in.
6. Simpler form looked for. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 02:46 UTC: mutants redone (ask priority fails 3/3, finish ack wait 3/3, note removed 1/1), stand-in 9/9; running client/run.sh /tmp/fcr/bin-variant /tmp/fcr/bin-after rows 30 20261229 (the fix's ask test through the WebTransport client, to show the cause). Next: findings, done
2026-12-23 02:41 UTC: counts done: ask 10/40 before vs 0/40 after, goodbye 0/0 (counts/rows.rows). Next: mutants in /tmp/fcr/src-47e0cb773 (CARGO_TARGET_DIR=/tmp/fcr/target-after), stand-in, findings
2026-12-23 02:25 UTC: counts running: /tmp/wt-ledger/docs/queue/FLAKY-CHECKS-FIX-REVIEW/counts/run.sh /tmp/fcr/bin-before /tmp/fcr/bin-after rows 40 20261228 (bins from 4a4e1d1cd, 47e0cb773; resume with SKIP=n). Verified: wtransport 0.7.2 driver channel(4)/result? in the crate built. Next: mutants (ask priority, finish ack wait, watch note), stand-in
2026-12-23 02:23 UTC: building both trees' unit-test binaries in /tmp/fcr (CARGO_TARGET_DIR=/tmp/fcr/target); next: 40 interleaved runs each, seed 20261228
2026-12-23 02:22 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/flaky-checks-fix`, `47e0cb773` (PR 699, into `claude/release-gather-fixes`, a fast-forward); CI's gate and deploy on it owed.
Fixtures: one 4-core cloud container, the lib unit-test binary of each tree built here, debug, whole-suite runs, failure counts only.
Counts redone, 40 interleaved each, seed 20261228: ask test 10/40 before (4a4e1d1cd), 0/40 after (p 0.0005); goodbye 0/40 both.
Cause shown: the fix's ask test with only its client put back to WebTransport fails 7/30 against 0/30 for raw QUIC, interleaved (p 0.005); wtransport 0.7.2's four-place uni queue and `result?;` read in the crate built.
No test weakened: the ask test's precondition is now the whole fill and the ask handed to QUIC; the goodbye test now also checks each frame's bytes and runs the same `Link::finish`.
Mutants redone: ask at fill priority 3/3 fail; `finish` without its ack wait 3/3; the watch's note removed 1/1; the old navigation wait fails a stand-in 6/6, the new passes 9/9.
Nothing outside the brief; comment budget and line-doc sizes ok. Minors m1 (a new clippy type_complexity), m2 (the watch's map never cleared).
Not done: this session's push of 47e0cb773 to a new `claude/release-*` branch to run CI was refused by its permission check; CI runs at the merge. Local gate stops at its WASM prerequisite.
Findings: `docs/queue/FLAKY-CHECKS-FIX-REVIEW/findings.md`.
For the owner: the two flaky server tests now read the server through raw QUIC; the old client in the fixed test still fails, the fixed test does not, so the flakes were the test's client, not the server. Ready to merge once CI runs on it.
