# EXACT-WRITES-BOUNDED-FIX-2: mutants (measured, this container, 2026-12-26)

`claude/exact-writes-bounded` at `ccb05fd08`, `cargo test --release --lib exact`; mutants applied with
`../EXACT-WRITES-BOUNDED-FIX-REVIEW/mutants.py` (removed, acks, insend) and by hand (front: an exact ask `push_front` in `Planner::push`).

| Mutant | Fails |
|---|---|
| `is_exact` without `f < frames` (`a09efc571`'s form) | `without_exact_room_out_of_range_asks_are_not_held_without_bound`, `without_exact_room_an_out_of_range_ask_is_refused_past_held_exact_asks` |
| removed | `exact_frames_read_and_unsent_are_bounded` |
| acks | `an_exact_ask_is_not_held_behind_fills_unacknowledged` |
| insend | `a_view_ask_is_not_held_behind_exact_asks_unacknowledged` |
| front | `without_exact_room_view_asks_pass_exact_asks_held_in_order` |

Unmutated: 15 of `-- exact` pass. Note: a mutant built in a second work tree into the same `CARGO_TARGET_DIR` left its test
binary in place for the main tree until its sources were touched; the suite figures are from after that rebuild.
