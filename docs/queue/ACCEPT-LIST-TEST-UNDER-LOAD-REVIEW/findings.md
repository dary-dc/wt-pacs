# ACCEPT-LIST-TEST-UNDER-LOAD-REVIEW, 2026-12-27 (blind: this session wrote none of the work)

Reviewed: `claude/accept-list-test-under-load` at `8c7253d6f` (fix `9d7d0a467`), PR 1055, against its parent
`claude/list-in-the-product` `13df05f20`. Fixture: one 4-core cloud container, four `while :; do :; done` burners,
the debug test binary run `--exact` on `the_accept_says_list_only_when_offered_or_by_default`. Container times, not a phone's.

## Claims rerun

* **Reproduced on the parent (measured):** interleaved par/fix, 20 each (`run.sh`, rows in `interleaved/rows.txt`):
  parent 11 of 20 fail, fix 20 of 20 pass. Every failure is `left: [1, 2]`, `right: [2, 1]`.
* **The cause (sourced):** wtransport 0.7.2 `src/driver/mod.rs`, `accept_uni`, after `Stream::accept_uni(quic_connection)`:
  `tokio::spawn( async move { let stream_h3 = match stream_quic.upgrade().await { ... wt_slot.send(stream_wt);`:
  each uni stream's header is read on its own task, so the hand-over order is the order the headers finish, not the open order.
* **Stream id is the server's walk order (read):** `link.rs` `MediaSender::send` opens the frame's stream with
  `connection.open_uni().await?` inside the sequential `drive` loop; a walk's frames are not spawned (only asks beside an
  exact file are, after the open). QUIC ids of one type rise in open order (RFC 9000 §2.1).

## Mutants redone on `8c7253d6f` (`mutants/`)

* `list` told to a dial with no `list=` (`_ => true` in the accept's match): fails at the `was told` assert.
* The walk from its far end (`let [to, from] = self.walk.pop_front()?;` in `walk_step`): fails, `?list=1`, `[1, 2]` vs `[2, 1]`.
* The walk's stream priority reversed (`walk_priority`): survives this test, which now reads open order only; it fails
  `link.rs`'s own `a_later_lists_head_outranks_what_earlier_lists_began`, so nothing is left uncovered.

## Nothing beyond the cause

The product code is unchanged; `server.rs` changes only inside `mod tests`. `docs/lines/transport.md`'s rewordings
keep each line's meaning and were forced: the parent's file is exactly 12 288 bytes, the gate's cap; the fix's is 12 277.
Simpler form looked for: sorting `(id, frame)` pairs is the least that reads open order; none simpler found.
Server suites green on `8c7253d6f`: 220 passed, 4 ignored, the other targets green. Comment budget ok.
`scripts/gate.sh --quick --no-browser` stops at its prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
missing, no `wasm-pack` here; not installed): `gate.log`. No CI check ran on `8c7253d6f`.

## Minors (no blocker)

* **m1.** The row's Result says the failures are "all on the opening-ask cases". Not reproduced: 4 of the 11 here fail on
  `?list=default` (no opening ask), 6 on `?ask=fill:0-0&list=1`, 1 on `?ask=fill:0-0&list=default`. The cause is the same.
* **m2.** The test's doc names the mutant "the planner walking a range from its far end"; `planner.rs`'s `range()` reversed
  survives (it builds the names, not the walk). The mutant that fails is `walk_step`'s. One word would say which.

ready to merge: claude/accept-list-test-under-load, 8c7253d6f
