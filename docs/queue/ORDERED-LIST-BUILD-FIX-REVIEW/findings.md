# ORDERED-LIST-BUILD-FIX-REVIEW: findings

Blind (this session wrote none of ORDERED-LIST-BUILD, -LEANER or -FIX), 2026-12-30, of `claude/ordered-list` at
`a974573ffc` (PR 1101, draft into `claude/release-v0`), from `36a13101a6`, against `ORDERED-LIST-BUILD-REVIEW/findings.md`.
Verdict: **ready for the trial: `claude/ordered-list`, `a974573ffc`**, with one minor (m2 half closed) for the minors' row.

## Claims rerun (measured, this container)

* `cargo test -p series-server`: 222 passed, 4 ignored; `--features lab-levers`: 247 passed, 4 ignored.
* `client/transport/ts/build.sh`, `dist/session.js` at its pin; `ts/test/run.mjs` and `downloader.test.mjs` all pass.
  `scripts/comment_budget.sh` ok; `docs/lines/transport.md` 12 271 bytes (`claude/release-v0` already contained).
* CI on `a974573ffc` (read): gate-passed, product, native, lab, parts, deploy all success.
* Not run: `scripts/gate.sh` whole (no wasm-pack here); no browser.

## Closed by the findings' words

* **B1** closed: `run.ts` `aFrameFinishedAfterTheListDroppedItIsTaken`, through the real `TransportSession`; the mutant fails it.
* **B2** closed: `bytes_sent_and_awaiting_their_acknowledgement_are_not_unsent`, every datagram into the server dropped
  (`Gate::RecvDropped`), so nothing sent can be acknowledged; the `self.offset` mutant fails it at its 2 s wait, the
  built `send_buffer.rs` checked to carry it. 5 of 5 pass unmutated.
* **B3** closed: `aNewConnectionIsSentTheWholeList`, its first check; `adopt`'s line removed fails it.
* **m1** closed (`aKeepPartKeepsTodaysAsks`), **m3** closed (`WIRE.md` now says what `list_frames` returns; the unit
  test pins both indices), **m4** closed (a counted loop, no box).
* **m2 half closed.** The guard in `sendList` (`landedHere.session === session`) is now tested: removed, a frame landed on
  the old connection is asked by name on the new (P3, caught). The reset in `arrived` is not: replaced so that the first
  connection's set is kept for ever (P4b), or so that the set is carried across connections (P4c), every test passes.
  The FIX's "set once, never reset" was caught only in the form that removes the line (P4a), by an earlier test.
  Derived, reading `arrived` and `sendList`: P4c asks by name, once a frame lands on the new connection, a frame landed on
  the old one (m2's cost: order, not frames); P4b lists a frame landed on the second connection and wanted back, which
  that server skips as written, so it comes only after the silence watch. The code as written is right.

## Mutants redone (measured; each alone, then reverted; raw: `mutants.log`)

The seven of the findings and the FIX: `fill && owed` (P1), the patch's `self.offset` (S1), `adopt`'s list (P2),
`landedHere`'s guard (P3), `landedHere` never reset (P4a caught; P4b–d survived), `listed` beside a keep part (P5), a
dropped frame kept in `wanted` (P6). Six caught as written; the seventh caught in one of its forms only.

## Nothing else changed; the simpler form

Seven files, each serving a finding: the tests, `stub.ts`'s `envelope` exported for B1, `gated_connection` split out of
`gated_fill` for B2 (no change to the tests that use `gated_fill`), `WIRE.md` two lines, `planner.rs` the loop, the line
doc's one line. No product line but `list_frames`' loop; no flag; nothing simpler found.

## Minor (for the row that gathers minors; no fix row of its own)

* **m2'.** In `aNewConnectionIsSentTheWholeList`, land one frame on the new connection before wanting 40 back, then want
  that frame back too: 40 must be listed (fails P4c) and the new frame asked by name (fails P4b, P4d).
* `WIRE.md`'s "at the frame past the series" is the range's far end (`a.max(b)`): `[8, 12]` of 10 names 12, not 10. Exact
  enough; one word ("the range's last frame") would pin it.

## Fixtures and limits

Server unit fixtures on loopback QUIC with a gated socket; the page's fake sessions and the stub WebTransport; one cloud
container; no browser, no real link, nothing timed. Mutants are the seven named and three more forms of one; no others tried.

For the owner: the fix added a test for each of the seven gaps the first review found, and breaking the code on purpose
now fails six of them as intended. The seventh, the page forgetting per connection which frames already arrived, is
tested on one side only: two other ways of breaking it still pass. The code itself is correct, so this does not stop the
trial; the one extra test that closes it is written out above for whoever gathers the small fixes.
