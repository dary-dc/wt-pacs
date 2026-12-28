# FILL-FRAMES-ASKED-THEN-ACKED-REVIEW: findings

Blind review, 2026-12-28, of `claude/fill-frames-sent-twice` `f5b937970b` (draft PR 1090 into
`claude/iphone-scheme-check-stall`), against the brief, its plan and §Reviews of `docs/queue-measure-2026-12-22.md`.
The reviewer wrote none of the work. No new run.

**Verdict: one blocker, B1 (a flaky test); the fix, its reading and its counts stand. Not ready to merge.** B1 goes to
the appended row FILL-FRAMES-ARRIVAL-TEST-HELD and its review; m1 and m2 are minors.

## What was rechecked

* **The six frames' times, reread** from run 52209410254's `relay.log` and `server-N.out` with `six.py` (here, written
  for this review): ask at the relay, the relay's first `from the server` line for the frame, the server's next
  `ask written|ranked up|answered` line after the ask and its own. All equal the page's §Why an ask is served late table
  and the earlier review's M1 table to the millisecond (51.027/51.028 and 25.562/25.563 are truncation against rounding);
  waits 0.153 to 2.574 s; visit 3's and 22's waits behind asks 5, 6 and 9, 10 recomputed (0.913, 0.308 s; 0.954 s)
  (*measured*, recomputed).
* **The cause, read against the source.** `planner.rs` `ASKS_AHEAD = 8`; `tuning.rs` sets no `send_window` by default;
  quinn-proto 0.11.19 `TransportConfig::default` `send_window: (8 * STREAM_RWND)`, `STREAM_RWND = 12500 * 1000 / 1000 *
  100` = 1 250 000, so 10 000 000 B; `send_frame` awaits `media.send` whole before the loop's next step. The reading
  stands (*read*).
* **The fix read** (`db93d4a3d7`; server unchanged to the tip). `underway` polls `stopped()` once; in the patched quinn
  `send_stream_stopped` returns ready for a freed stream (finished and acknowledged: `ClosedStream` → `Ok(None)`), a
  stop, or a connection error, and pending otherwise, so "underway" is what the page says. `ask_arrived` is called only
  for a `RequestFrame` read from the control stream; the planner's own `Command::Frame`s are not marked and are written
  as before. A second fill of the same frame clears its mark (`written`). `forget_acked` and the `Option<u32>` task
  result are gone; no flag added. Held handles last the session, as `unacked_fills` did. The simpler form: none found.
* **m2's race.** `frame-session.ts` `pumpFramedStream` cancels a stream after its read loop ends; a stream read to its
  end is closed, and one cut short is a failed read. A stop that follows an ask the fill answers needs a failed read of
  a stream the server wrote whole, which is the session failing. The page's reading stands (*read*).
* **Tests on `7116106679`** (its `link.rs` and `pipeline.rs`; the tip's tests, `tests.diff` hunks only): the arrival
  test fails, "frame 0 carried 2 times"; the delivered and stopped tests pass. With m2's mutant D (`forget_acked`
  never removing) the stopped test fails 3 of 3, "frame 1 was not written again: [2, 3]". As the page says.
* **Mutants at the tip**, each caught: arrival marks every stream (`contains_key`): the delivered test ("frame 2 was not
  written again") and the stopped test fail; no mark at arrival: the arrival test fails ("frame 0 carried 2 times");
  the serve takes every stream as underway: the stopped test and the arrival test fail.
* **Run 52221653610's counts recomputed** from `counts.txt`: `base` 11 frames twice in 6 visits, 4 asked before whole,
  9 whole (1, 4, 15 short), bytes 1.023× to 1.118×, median 1.042×, median twice 1; `fix` 5 in 3 visits, 0 asked before
  whole, 12 whole, 1.023× to 1.103×, median 1.042×, median twice 0. `ask answered by the fill's stream` once each in
  `server-14.out` and `server-17.out`. The protocol (`02d801a651`) precedes the job's base change (`758352d816`); the
  job's base fetch is `7116106679d6`. All as the page says.
* **Merged onto the target's tip** `bd8c3db96f`: no conflict (scratch merge `e6b62a286a`). There: comment budget ok;
  line docs within 12 288 B; `cargo test -p series-server` 196 passed, `--features telemetry` 202 passed.
  `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM build): the gate did not run whole;
  CI ran no check on `f5b937970b`. Log: `gate.log`.
* **Nothing outside the brief**: `link.rs`, `pipeline.rs`, `server.rs`, the job's base and heading, `twice.py`, the
  evidence page and its rows, one paragraph in `WIRE.md`, two lines in `transport/design.md`, a dated note in
  `exact-frame-behind-the-fill.md` (its `684b8fc87` `downloader.js:463` source read: "The head is asked at once"), the
  line doc.

## B1: the arrival test fails on a correct tree under load (*measured*, this container, 4 cores)

`an_ask_that_arrives_while_the_fill_carries_its_frame_is_not_written_again` fails its own precondition, "the server
was not held writing frame 1 when the ask came", with the tip unchanged: 1 of 11 runs of the four `an_ask` tests
together (`cargo test -- an_ask`), 2 of 30 and 6 of 48 runs of the test alone six at a time; 0 of 3 whole-suite runs
and 0 of 5 alone. With the assertion printing what came, all 6 were `Ok((0, true))`: the server took the ask and
ranked frame 0's stream up before it began frame 1's write. The test sends the ask once frame 0 is written; between
that and the loop's next write lies frame 1's read, and an ask that lands in it is served at once. The product did
the right thing; the test's ordering is a race it loses under CPU contention, so the gate would go red at random.

Fix (row appended): make the ask land while the server is held, simplest first: (a) a send window of two frames and
the ask after frame 1 is written, so frame 2's write is the one held (if the planner still reads between, it does not
help: say so); (b) a test-only note when a write begins (`written` already notes its end), and the ask after frame 1's
begin is seen; (c) the setup repeated, bounded, until the precondition holds. The assertion kept; the test run 50 times
six at a time with no failure, and its mutants (no mark at arrival; `7116106679`) still failing.

## m1 (minor): one prediction reported as held that missed

The protocol predicts `base` "0 to 4 twice a visit"; results say "`base`'s 0 to 5 a visit ... hold". Visit 18 had 5:
the prediction missed by one and should be reported so.

## m2 (minor): one derived figure off by a byte

67 812 443 B over 56 frames is 1 210 936.48 B, not 1 210 937; the 0.009× and 0.036× it feeds are unchanged.

## For the owner

The server change is right: when the page asks for a frame the server is already sending, the server now remembers
that at the moment the ask arrives, and the copy in flight answers it, so the frame is not sent a second time. The
six late-served frames' times, the run's counts and the tests' failures on the old code all check out. One of the new
tests is not reliable: on a busy machine the server sometimes handles the ask a moment earlier than the test expects,
and the test then fails although the server behaved correctly. That would make the shared checks fail at random, so a
short row fixes the test before this merges.
