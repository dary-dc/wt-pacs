# FILL-FRAMES-ARRIVAL-TEST-HELD-REVIEW: findings

Blind review, 2026-12-28, of `claude/fill-frames-sent-twice` `07a29782eb` (draft PR 1090 into
`claude/iphone-scheme-check-stall`), against FILL-FRAMES-ARRIVAL-TEST-HELD's brief and plan and §Reviews of
`docs/queue-measure-2026-12-22.md`. The reviewer wrote none of the work.

**Verdict: no blocker. Ready to merge: `claude/fill-frames-sent-twice`, `07a29782eb`.** Not merged (the row's rule).

Fixtures, for every count below: this container, 4 cores, debug build, loopback, the test binary run directly
(`rep.sh`, `mix.sh` here); the load is copies of the test itself, and in one set four busy-loop shells besides.
Nothing here is a phone's or a network's time.

## What changed (*read*, `git diff f5b937970b 07a29782eb`)

Three files: `link.rs` (a test-only `written::Note` with `Begun(frame)`, noted in `send_frame` before either
`media.send`, beside the existing `Written(frame, ask)`), the arrival test's wait in `server.rs` (`Begun(asked + 1)`
instead of `(asked, false)`) and its type in `dimmed`/`until_written`, and two lines of `docs/lines/transport.md`.
Every new line in `link.rs` is under `#[cfg(test)]`; no product line moved. The precondition assertion, the test's
name and its doc comment are unchanged, so the page and `WIRE.md` rightly were not touched.

Why it holds (*read*): `Begun(1)` is sent inside `send_frame` with no await before `media.send`, whose write blocks on
the one-frame send window that frame 0 fills while the relay is dark. The ask is marked by `read_asks` on its own task
(`server.rs` `fills.ask_arrived`), while the loop cannot serve it until the write returns. So the ask now always lands
while the loop is held; before, it could land during frame 1's read and be served at once (`Ok((0, true))`).

## Counts rerun (*measured*)

| tree | run | failed |
|---|---|---|
| tip `07a29782eb` | the test alone, 54 runs six at a time | 0 of 54 |
| tip | the five tests matching `an_ask` (the four in `server.rs` and the planner's), one test thread, 20 runs one at a time | 0 of 20 |
| tip | the same, 24 runs six at a time, one test thread / four test threads | 0 of 24 / 0 of 24 |
| tip, `f5b937970b` interleaved | the test alone, 96 runs each, twelve at a time | 0 of 96 / 0 of 96 |
| tip, `f5b937970b` interleaved | the test alone, 48 runs each, six at a time, four busy loops | 0 of 48 / 1 of 48 |
| `f5b937970b` (the parent) | the test alone, 48 runs six at a time | 2 of 48 |

All three `f5b937970b` failures are the precondition ("the server was not held writing frame 1 when the ask came"),
so B1 reproduces here, but rarely: 3 of 192 against the tip's 0 of 198. That alone is weak evidence (*derived*: at
the parent's 1.6 % rate, 0 of 198 by chance has probability about 0.04); the reading above, not the count, is what
makes the test deterministic.

## Mutants (*measured*, each 6 at a time)

* `7116106679`'s `link.rs`, `pipeline.rs` and `server.rs` product code with the tip's tests and the tip's test-only
  note grafted on (`mutant-parent.diff`): 10 of 10 failed, "frame 0 carried 2 times" (`[0, 0, 1]`); the precondition
  held in every run.
* The tip with no arrival mark (`read_asks` never calls `ask_arrived`, `mutant-no-mark.diff`): 10 of 10 failed,
  "frame 0 carried 2 times".
* The new note mutated, `Begun` sent after the write (`mutant-begun-after.diff`): 6 of 6 failed, "the fill never
  began its second frame" (the 10 s timeout): the test depends on the note's place.

## Suite, budget, merge (*measured*)

* `cargo test -p series-server` 196 passed, `--features telemetry` 202 passed (4 ignored each), at the tip and on a
  scratch merge into the target's tip `21e8f00af6` (`d1d12923b5`, no conflict; the target touches `server/telemetry`).
* `cargo check --tests --features lab-levers` builds; its one `mut` warning (`server.rs:3141`) predates this change.
* Comment budget ok; `docs/lines/transport.md` 12 286 B, within 12 288.
* `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM build): the gate did not run whole
  (`gate.log`). CI ran no check on `07a29782eb` (the PR's base is not the release).

## The simpler form

(a) two frames of window moves the race to frame 2's read, as the work says (*read*); (c) a bounded retry is more code
and hides the race. Making the existing note mean "begun" would change what `until_written` means for the other
`an_ask` tests and for the rank-up note, which has no begin. (b) as built is the least change found.

## Minors

* m1. The note's doc comment (`Written`: "`(frame, ask)`, and `(frame, true)` for a fill's frame ranked as an ask")
  moved from `watch` to the variant; `Begun` has none. Its meaning is plain from its one call site; no change asked.

## For the owner

A test added with the fix for frames sent twice sometimes failed on a correct server when the machine was busy,
because the test sent its question a moment too early. The change makes the test wait until the server has started
sending the frame it should be stuck on, using a marker that exists only in test builds; the server itself is
untouched. Rerun here, the test never failed in about 200 runs under load, while the old version failed 3 times in
about 200, and the test still catches the original bug and a server without the fix. It is ready to merge into the
branch it targets.
