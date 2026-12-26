# EXACT-WRITES-BOUNDED-FIX-REVIEW: findings

Reviewed 2026-12-26, blind (this session wrote none of the work): `claude/exact-writes-bounded` at `a09efc571` (PR #1026, draft,
into `claude/release-gather-13`), against `bf428ac6f` and the plan of EXACT-WRITES-BOUNDED-FIX in `docs/queue-measure-2026-12-22.md`.

Fixtures and limits: this cloud container, `cargo test --release` of `series-server`'s library tests, loopback QUIC through the
tests' UDP relay (it drops the server's datagrams so frames stay unacknowledged), the 8-entry paired `Fixture`; the planner's tests
are pure. Behaviour only: no time here says anything about a phone or a network. `scripts/gate.sh` not run (the review ends in fix
rows); CI did not run (a PR into `claude/release-gather-13` starts none).

## The brief's claims, rerun (measured)

| Claim | Rerun | Result |
|---|---|---|
| probe `a_view_ask_is_not_held_behind_exact_asks_unacknowledged` passes on the fix | 3 of 3 runs | passes |
| the same probe on `bf428ac6f` | `[9, 64]`, then `[64]` alone | fails at 9; fails at 64 |
| mutant: bound removed (`exact_room` always `true`) | `-- exact` | `exact_frames_read_and_unsent_are_bounded` fails (`server.rs:2700`) |
| mutant: the `acks.len()` form (exact writes into `acks`, room and wake on `acks`) | `-- exact` | `an_exact_ask_is_not_held_behind_fills_unacknowledged` fails (`server.rs:2753`) |
| mutant: the wait back in `send` (`exact_room` `true`, `while exact_writes.len() >= ASKS_AHEAD` before the spawn) | `-- exact` | the probe fails (`server.rs:2803`) |
| exact asks in their order once room returns | mutant: an exact ask pushed to the front of `in_hand` | `without_exact_room_view_asks_pass_exact_asks_held_in_order` fails |
| 13 exact tests, the library suite | twice | 13 pass; 202 passed, 5 ignored (beside this review's probe) |

The mutants are `mutants.py` in this folder. The loop's `exact_write_ended` wakes only while an exact write is in flight
(`JoinSet::join_next` is cancel-safe in the `select!`), so a `Wait` with exact asks held always has a wake (read).

## B1 (blocker): asks out of range past `exact_from` are held without bound while the exact band has no room

*Read.* `Planner::is_exact` is `f >= exact_from`, with no upper bound, and exact asks no longer count toward `ASKS_AHEAD`
(`asks_ahead`). `push` drops only a repeat of a frame already in hand. So while `exact_room` is false, every ask of a distinct
frame number at or past `exact_from`, in range or not, is read from the control stream and kept in `in_hand`; an out-of-range one
is refused only when it is served, and it is not served until room returns. A client that leaves 8 exact frames unacknowledged and then
asks frames `frames, frames+1, …` grows the session's memory without bound, and `push`'s scan makes it quadratic in CPU. On
`bf428ac6f` the planner read no more than `ASKS_AHEAD` ahead whatever was asked.

*Measured.* `probe.diff` (a planner test added for this review, not pushed to the branch): `Planner::new(16).exact_from(Some(8))`,
100 steps of `next(false, …)` fed 10 000 out-of-range asks (frames 16 and up). Fix `a09efc571`: 10 000 asks held, fails. The same
test in `bf428ac6f`'s form (`next(poll)`): passes (held ≤ `2·ASKS_AHEAD + 8`).

In range the hold is bounded by the exact file's entries (once per frame), which is the plan's intent.

## m1 (minor, wording)

`link.rs` `send`: "so the next ask's stream opens while this one waits for room" — the write no longer waits for room there; it waits
for its acknowledgement.

## Verdict

Not ready to merge: B1. Fix rows EXACT-WRITES-BOUNDED-FIX-2 and its review appended to `docs/queue-measure-2026-12-22.md`.

In plain words: the fix lets ordinary asks go past lossless ones that are waiting, as it should, but while the lossless ones wait the
server now keeps every lossless-looking ask it is sent, even for frames that do not exist, and keeps them until the wait ends. A
misbehaving app could make the server hold an endless list. The next fix counts only real lossless frames as held, so a bad ask is
refused at once as before.
