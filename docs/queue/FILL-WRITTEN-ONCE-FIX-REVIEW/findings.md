# FILL-WRITTEN-ONCE-FIX-REVIEW: findings

Blind review of `claude/fill-written-once` at `a86e91d9b` (draft PR 667 into `claude/sent-bytes-fix`, base `56e6a4ddd`, which
has not moved) against `de4f1f7bc`, 2026-12-22, by a session that wrote none of it. Nothing merged, nothing pushed to the branch.

## Verdict

**Ready to merge: `claude/fill-written-once`, `a86e91d9b`** (not merged), once the merged tree's gate runs green, which no
container here can run (m2 of the first review, still open). B1, M1 and m1 closed; no blocker; one minor (n1).

## B1, closed (rerun and mutated)

`onEnded` passes `filling && last === to && next >= from && next <= to`; `unwritten` clears the wanted set and `filling` only
then and forgets the ended frames it names either way (`client/transport/downloader.js`). `downloader.test.mjs` passes at
`a86e91d9b`. Mutants, each run on the whole file:
* `downloader.js` of `de4f1f7bc` under the new test: fails, runs `[[0,7],[10,17],[12,17]]` (the first review's probe, kept).
* guard `filling` alone, and `true`: the new test fails.
* guard without `last === to`; without the `next` range; with only one side of the range: all pass (n1).
* the stale path's `forget` dropped (made conditional on `running`): three other downloader tests fail.

## M1, closed (read)

WIRE.md's *A client built before the change*, at the base `56e6a4ddd`: TS `onControl` acts on `frame_error` only and the body
is `JSON.parse`d, so an unknown op is ignored; WASM `pump_control` has `Err(_) => break` and `FodMsg` is
`#[serde(tag = "op")]` with no `#[serde(other)]`, so an unknown op ends the reader; native `refusals` turns any other message
into an error that ends the session. The clause says each; corrected in place, with the earlier wording named.
WIRE.md's *A late `fill_ended`* matches the code above.

## m1, closed (rerun and mutated)

`a_fill_ended_leaves_the_session_up`: `cargo test -p native-client` 17 pass, 1 ignored. With the `FillEnded` arm deleted,
and with it turned to `return`, the test fails. `refusals` and `read_fod` take `impl AsyncRead + Unpin` for it; the one
caller passes the `quinn::RecvStream` as before.

## Nothing else changed

`git diff de4f1f7bc a86e91d9b`: `client/native/src/transport.rs`, `client/transport/downloader.js` and its test,
`docs/WIRE.md`, `docs/lines/transport.md` (PR 667's row). No TS session, WASM, server or lab file. Consumer and cache tests
pass; comment budget ok.

## Minor

* **n1. Neither half of the guard is pinned by its own test** (mutants above). Theory (read): no run is issued while an
  ended frame is owed (`serveWant`: `ended.size === 0`), so a late `fill_ended` can only follow a run whose every frame
  landed or whose last frame was asked, and names `(to, to)` of that run; on such a message the halves agree. A test
  would need a later run ending on the same frame, which this reading finds no path to. Not a fix row.

## Not run

`scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM `pkg/`; no `wasm-pack` or `wasm32` here):
`gate.log` here. The WASM build and the browser steps; nothing rerun on the runners (the brief asks none).
