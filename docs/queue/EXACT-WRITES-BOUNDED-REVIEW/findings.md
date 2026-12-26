# EXACT-WRITES-BOUNDED-REVIEW: findings

Reviewed 2026-12-26, blind (this session wrote none of the work): `claude/exact-writes-bounded` at `bf428ac6f` (PR #1026, draft,
into `claude/release-gather-13`), against its parent `claude/defect-hunt-server-2` `98d3f47c7` and the brief and plan of
EXACT-WRITES-BOUNDED in `docs/queue-measure-2026-12-22.md`.

Fixtures and limits: this cloud container, `cargo test --release` of `series-server`, loopback QUIC through the tests' UDP relay
(the relay drops the server's datagrams to keep frames unacknowledged), the 4- and 8-entry `Fixture` series. Behaviour only; no time
here says anything about a phone or a network. `scripts/gate.sh` not run (a review that ends in fix rows; the branch's CI shows no check
run on `bf428ac6f`: a PR into `claude/release-gather-13` starts none).

## What the brief asks, rerun (measured)

| Claim | Rerun | Mutant redone | Result |
|---|---|---|---|
| `exact_frames_read_and_unsent_are_bounded` un-ignored, passes | passes | the `while ask_writes.len() >= ASKS_AHEAD` loop deleted | fails at `server.rs:2697` (held > `ASKS_AHEAD`) |
| `an_exact_ask_is_not_held_behind_fills_unacknowledged` passes | passes | spawned into `acks`, bounded by `acks.len()` (the F1 form) | fails at `server.rs:2750` ("the exact ask waited behind 16 fills") |
| the exact-file tests green | 11 of `-- exact` pass | — | as claimed |
| suite | 200 passed, 5 ignored, twice | — | as claimed |

Nothing else in `link.rs` changed: the import, the field, `finish`'s second drain and the branch in `send` are the whole diff there;
`server.rs` changes only inside `mod tests`. The diff matches the plan's simplest form.

## B1 (blocker): a view ask is held behind `ASKS_AHEAD` exact asks unacknowledged

*Read.* The bound is awaited inside `Media::send`, on the session's loop: with `ASKS_AHEAD` asks' writes unacknowledged, the next ask's
`send` waits for the oldest to be acknowledged, and nothing behind it on the control stream is read meanwhile. And `ask_writes`
counts every ask beside an exact file (`ask && self.exact_from.is_some()`), view asks too, not exact writes alone as the review's brief
asks.

*Measured.* `probe.rs` (this folder; a test added to `server.rs`'s tests only for this review, not pushed to the branch): the server's
datagrams dropped, `n` exact asks made, then one view ask (entry 1); passes when the view ask's frame is written within 3 s.

| `n` exact asks before the view ask | branch `bf428ac6f` | parent `98d3f47c7` |
|---|---|---|
| 7 | passes | — |
| 8 | fails (3 s) | — |
| 9 | fails, 3 of 3 | passes (0.3 s) |
| 16 | fails | passes |
| 64 | fails | passes |

So the change adds a hold the exact band exists to avoid (`docs/transport/design.md`: a view ask is not held behind exact frames
queued). The existing `with_an_exact_file_a_view_ask_is_not_held_behind_exact_frames_queued` does not catch it: it makes exactly
8 exact asks, so its view ask is the 9th and waits only until the link comes back, which the test then allows.
Counting exact writes alone would not close it: the 9th exact ask would still wait on the loop, with the view ask unread behind it.

## n1 (not a blocker)

`a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank` failed 5 of 10 on the parent when run alongside the probe, and 1 of 1
on the branch in the same pairing; 10 of 10 and the full suite twice pass on the branch alone. Load-sensitive, before this change.

## Verdict

Not ready to merge: B1. Fix rows EXACT-WRITES-BOUNDED-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
