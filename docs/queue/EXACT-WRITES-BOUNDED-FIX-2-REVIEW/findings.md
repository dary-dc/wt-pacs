# EXACT-WRITES-BOUNDED-FIX-2-REVIEW: findings

Reviewed 2026-12-26, blind (this session wrote none of the work): `claude/exact-writes-bounded` at `881427310` (PR #1026, draft,
into `claude/release-gather-13`), against `a09efc571` and the plan of EXACT-WRITES-BOUNDED-FIX-2 in `docs/queue-measure-2026-12-22.md`.

Fixtures and limits: this cloud container, `cargo test --release` of `series-server`'s library tests, loopback QUIC through the
tests' UDP relay (it drops the server's datagrams so frames stay unacknowledged), the 8-entry paired `Fixture`; the planner's
tests are pure (`Planner::new(16).exact_from(Some(8))`: 8 view entries, 8 exact). Behaviour only: no time here says anything
about a phone or a network. "On `a09efc571`" below means the fix's `planner.rs` with `is_exact`'s one changed line put back,
which is `a09efc571`'s planner plus the tests (`a09efc571..881427310` touches no other planner line).

## What changed (read)

`a09efc571..881427310`: `Planner::is_exact` gains `&& *f < self.frames`; two planner tests; `link.rs` m1's comment; one line each
of `docs/transport/design.md` and `docs/lines/transport.md`. Nothing else in the planner, `link.rs`, `server.rs` or `pipeline.rs`.

## The brief's claims, rerun (measured)

| Claim | Rerun | Result |
|---|---|---|
| the previous review's `probe.diff` on the fix | 3 runs | passes |
| the same probe on `a09efc571` | 1 run | fails (`planner.rs:508`) |
| `without_exact_room_out_of_range_asks_are_not_held_without_bound` | fix / `a09efc571` | passes / fails |
| `without_exact_room_an_out_of_range_ask_is_refused_past_held_exact_asks` | fix / `a09efc571` | passes / fails |
| hold bounded, in range and out of range mixed: `probe2.rs` (this review) — 10 000 asks, view, repeated and distinct in-range exact, out of range, 20 000 steps without room; then room back | fix / `a09efc571` | most held never over `ASKS_AHEAD + 8` = 16 (asserted at every step), exact asks served in arrival order 8, 15, 9, 14, 10, 13, 11, 12 / fails |
| mutant: bound removed (`mutants.py removed`) | `-- exact` | `exact_frames_read_and_unsent_are_bounded` fails |
| mutant: the `acks.len()` form (`mutants.py acks`) | `-- exact` | `an_exact_ask_is_not_held_behind_fills_unacknowledged` fails |
| mutant: the wait back in `send` (`mutants.py insend`) | `-- exact` | `a_view_ask_is_not_held_behind_exact_asks_unacknowledged` fails |
| mutant: an exact ask pushed to the front of `in_hand` | planner | `without_exact_room_view_asks_pass_exact_asks_held_in_order` and `probe2` fail |
| mutant (new): `*f <= self.frames` | planner | `…_refused_past_held_exact_asks` fails |
| mutant (new): an in-range exact repeat not dropped | planner | `…_held_in_order` and `probe2` fail |
| `-- exact`; library suite (with probes 1–2) | twice | 17 pass; 206 passed, 5 ignored |

`mutants.py` is `EXACT-WRITES-BOUNDED-FIX-REVIEW/mutants.py`, unchanged. The loop's `Wait` arm pushes one ask only when no view ask
is in hand, so it does not break the bound (read, `server.rs` `steps`).

Gate (clean tree at `881427310`): `scripts/gate.sh --quick --no-browser --parts lab,native` green (`gate.log`); the product part
stops at its prerequisites here (`client/transport/wasm/pkg` absent, no `wasm-pack`), so its server steps were run by hand:
comment budget, `cargo test -p series-server` (204 passed), with `--features telemetry` (210 passed), the no-io_uring check — all
green (`server-steps.log`). Browser steps not run. CI did not run (a PR into `claude/release-gather-13` starts none).

## m1 (minor, no fix row): an ask out of range past `exact_from` now ends a running fill

*Measured* (`probe3.rs`): a fill 0..=5, its first frame served, then `Frame(16)`: refused on both; the next step is `Wait` on the fix
and the fill's frame 1 on `a09efc571` (and, by reading, on `bf428ac6f`, whose `keeps_the_fill` is the same unbounded predicate).
The frame does not exist, so this is a client's error path, and the result is the one any other refused ask already gives; the
fix's own result names it. Left for the owner: keep (one rule: a refused ask ends the fill) or keep the fill on such asks.

## Simpler form

None found: one bound on one predicate is the least that restores the planner's bound.

## Verdict

ready to merge: claude/exact-writes-bounded, 881427310

Not merged (the row's table line). At merge the transport line doc's "fix 2 review owed" becomes the merge.

In plain words: the server again refuses at once an ask for a lossless frame that does not exist, and while real lossless frames
wait it keeps at most a short, fixed list — checked with thousands of mixed asks, and every broken version tried was caught by a
test. One small side effect: such a bad ask now also stops a running "send me this range" request, as other bad asks already do.
