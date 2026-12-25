# Unit tests rerun (2026-12-25, this review)

quinn-proto 0.11.19 unpacked by `scripts/patch_crate.sh quinn-proto DIR` at `835ac5347` (patches: probe-every-space,
requeue-on-priority, port-only-mapped, unsent-stream-bytes). Both tests pasted into `mod tests` of
`src/connection/streams/state.rs`: `SERVER-WRITE-AHEAD-MODEL-REVIEW/header_before_priority.rs` (prints the first
STREAM frame's stream) and `SERVER-WRITE-AHEAD-MODEL-FIX/rank_reaches_the_queue.rs` (asserts). `cargo test --lib`.

| tree | review test, head before rank | review test, rank first | fix test |
| --- | --- | --- | --- |
| as patched | new (10) | new (10) | ok |
| requeue patch reversed (`git apply -R`) | old (5) | new (10) | fails: "head written before set_priority" |
| reversed, first assertion disabled | — | — | fails: "a begun stream raised above the old" |
| requeue kept, `reprioritize` re-pushes at 0 | old (5) | new (10) | fails: "head written before set_priority" |

Whole crate as patched: 314 passed, 1 failed: quinn-proto's own `requeue_stream_priority` (a lowered stream's queued
send still at its old rank; with the requeue the lowered stream goes after the other). Not run by the gate; the patch
came with the release (PR 852), not this branch.
