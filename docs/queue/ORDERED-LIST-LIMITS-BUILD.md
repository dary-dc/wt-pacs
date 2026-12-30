state: done
started: 2026-12-30 22:33 UTC
heartbeat: 2026-12-30 23:05 UTC
by: 4cRHR1nz
outputs: claude/ordered-list 2b7c5af0da, PR 1101

## Plan

Decided by the two reviewed rows, each with one proposal (so neither stops the row):
(a) LIST-MESSAGES-UNDER-OVERLOAD (fix, review holds): `way.diff` as it is, against `36a13101a6` (an ancestor of the branch; applies clean): `asks.rs`, a list never waits behind the bounded channel, planner reads lists outside ASKS_AHEAD.
(b) LIST-UNDER-WAY-LIMIT (fix, review holds): quinn's send window beside L, 2 MB unless the lab's `--send-window-bytes` sets it (the size stays open, 2 or 4 MB), and each frame's body handed to quinn in 64 kB `Bytes::slice` pieces; both only under `--shallow-send-buffer` (the list's switch), off by default.
Order: (a) first, tests pass, push; then (b) in `tuning.rs` (the window) and `link.rs` (`write_frame`'s pieces).
Tests: `list_model.rs` counts under way as quinn does (a piece freed when acknowledged whole), checks under way <= window after every write, frames 50 kB to 4.8 MB, the link never idle while the list has a frame; a unit test that under the shallow buffer the config's send window is 2 MB and the lever overrides it; one that a frame is written in pieces. Each new test mutated (no window, no pieces, the idle check).
Checked by: `cargo test --lib` (and `--features lab-levers`), the gate's repo steps; lines added/removed, product and test apart. Not timed. Ruled out: anything either page does not propose (n1's stray files are on another branch).

## Resume

2026-12-30 22:49 UTC: Built and pushed through 2b7c5af0da; gate log and mutants on the ledger. Next: read CI on PR 1101 at 2b7c5af0da, then ledger.py done with the result.
2026-12-30 22:43 UTC: (b) built: 2554dd1197 (window 2 MiB under shallow, 64 KiB pieces, model counts the window; 228/253 lib tests pass, mutants killed). Next: line doc transport.md, gate log, PR 1101 body, result.
2026-12-30 22:36 UTC: (a) way.diff built on claude/ordered-list 8d7b79a5be (226 lib tests pass). Next: (b) the send window under shallow (tuning.rs) and 64 kB pieces (link.rs write_frame), then the model test's under-way count.
2026-12-30 22:33 UTC: claimed. Next: the brief.

## Result

Done: both reviewed proposals built on `claude/ordered-list` (PR 1101, draft), off by default, nothing more: `8d7b79a5be` (LIST-MESSAGES-UNDER-OVERLOAD's `way.diff` as reviewed: `asks.rs`, a list never waits behind the session's channel) and `2554dd1197` (LIST-UNDER-WAY-LIMIT: under `--shallow-send-buffer` quinn's send window is 2 MiB, `UNDER_WAY`, unless the lab's `--send-window-bytes` sets another, and each frame's body goes to quinn in 64 KiB `Bytes::slice` pieces); docs `WIRE.md` §The list, glossary, line doc at `2b7c5af0da`.
Tests: `list_model.rs` now counts the window as quinn-proto 0.11.19 does (a chunk taken up to the window's room, freed a round trip after its last byte, acknowledged whole), checks under way ≤ window after every chunk written and that the link never idles while a frame waits on the window, with frames of 50 kB, 250 kB, 2.1 and 4.8 MB, on links the window fills (rate × round trip + 64 KiB ≤ 2 MiB); new unit tests for the window setting and the pieces.
Mutants (measured, each alone, reverted; `mutants.log`): body written whole, the window ignored, no window under the shallow buffer, 1 MiB pieces, links past the window's ceiling: each fails; the model's acknowledgements never freeing hangs the test (killed by hand).
Lines (from `a974573ffc`): product +130 −19 (`way.diff` about 100 of them), test +242 −35, docs +14 −3.
Checked (measured, one cloud container): `cargo test --lib` 228 passed, `--features lab-levers` 253; comment budget, line doc 12 286 bytes, personal paths, quinn patches by hand. `scripts/gate.sh` stopped here at its WASM prerequisite (`gate.log`; links' 3 unresolved are the base's); CI on `2b7c5af0da` all green (gate product, lab, native, deploy; read). Not timed; no QUIC, disk or browser in the model.
For the owner: the ordered list now has both limits the two studies settled on. The server's newest list can no longer wait behind older messages, and under the list switch the server keeps at most 2 MiB unacknowledged on the network, handing each image over in 64 KiB pieces so the link stays busy. The test of the server's real loop shows those two promises hold on every link the 2 MiB fills, for images from 50 kB to 4.8 MB. The size, 2 or 4 MiB, is still yours to choose after the trial; the trial can set 4 MiB with `--send-window-bytes`.
