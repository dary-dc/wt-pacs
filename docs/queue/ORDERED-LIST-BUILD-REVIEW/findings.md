# ORDERED-LIST-BUILD-REVIEW: findings

Blind (this session wrote none of ORDERED-LIST-BUILD or ORDERED-LIST-LEANER), 2026-12-30, of `claude/ordered-list` at
`36a13101a6` (PR 1101, draft into `claude/release-v0`), against both briefs and `LIST-DESIGN/page.md` draft 5.
Verdict: **fix rows** (ORDERED-LIST-BUILD-FIX and its review), not yet ready for the trial. The design is built as the
spec says; two lines that carry its promises have no test that fails when they are broken.

## Claims rerun (measured, this container)

* `cargo test -p series-server`: 221 passed, 4 ignored. `--features lab-levers`: 246 passed, 4 ignored.
* `client/transport/downloader.test.mjs`: all pass, the list's case included. `client/transport/ts`: rebuilt to its
  pin (`manifest.sha256` checks), `test/run.mjs` all pass.
* CI on `36a13101a6`: product, native, deploy, parts green; lab red on
  `a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank`, a test the diff does not touch (0 lines of it
  changed); here it passes 5 of 5 alone and in the full lab-levers run. Read as flaky, not as this branch's; a CI
  re-run is owed and is not this row's to start.
* Not run: `scripts/gate.sh` whole (no wasm-pack here, as both rows found); no browser.

## Mutants redone (measured; each applied alone, then reverted; raw: `server-mutants.log`)

Server, all caught but one: list takes its last unwritten frame; the written bit never set (model: "14 written twice
by lists"); a list clears every bit (F3); a list frame ranked as an ask (F1, in the model's link); the loop never waits
on room; a written frame asked by name skipped; `Link::room` ignores L; a list keeps the fill; `want` read as
`end_stream`; a list's repeated frame kept.

**Survived**, server: the patch's `unsent_len` returning `self.offset` (every byte the stream still holds, sent and
unacknowledged included) in place of `self.offset - self.unsent`. `under_the_shallow_buffer_a_frame_waiting_unsent_leaves_no_room`
passes, since on loopback the stream is acknowledged and dropped within its 5 s wait. The patched source was checked to
carry the mutant (`target/.../send_buffer.rs`).

Page (`downloader.test.mjs` and `ts/test/run.mjs`): caught: no ask by name; the same-list check against every frame
sent. **Survived**: `frame-session.ts` `fill && (owed || fill.takesAny)` cut to `fill && owed`; `adopt`'s
`if (listed()) serveWant()` removed; `landedHere` never reset per connection; a frame dropped from the list kept in
`wanted`; `listed()` true beside a keep part. The page test's fake session sets `want` itself, so `FrameSession.want`
has no test at all.

## Blockers

* **B1. A frame the server finishes after the newest list dropped it is not proven to reach the page.**
  `FrameSession.want` sets `takesAny` so that `deliver` passes such a frame on; cut it and every test passes. Derived
  (reading `frame-session.ts` `deliver` and `planner.rs` `list_step`): the bytes would be dropped by the session, the
  page would list the frame when the reader returns, the server would skip it as written, and it would never come
  (only the page's silence watch would end the wait). This is §2.3 and LEANER's "kept, not dropped".
* **B2. The shallow buffer's count is not proven to be *unsent* bytes.** §4: "It does not grow with the round trip:
  bytes sent and awaiting their acknowledgement are not in it." The mutant counting those too passes. Read, the patch
  is right (`offset` is the end written, `unsent` the first byte not yet sent); the test is what is missing.
* **B3. A new connection is not proven to be sent the list** (§3.1). With `adopt`'s line removed, a re-dial is sent
  only the dial's opening run, and nothing more until the reader moves (derived).

## Minors (gathered by the fix, no row of their own)

* m1. `listed()`'s `!(cfg.keepMs > 0)` (a *wider* or *whole series* visit keeps today's asks, §8.4) has no test.
* m2. `landedHere` reset per connection has no test (without it a re-dialled page asks by name what the new server
  never wrote: it still comes, at ask rank, so it costs order, not frames).
* m3. `docs/WIRE.md` §The list says a refused list's `frame_error` names "its first frame"; `list_frames` names the
  frame past the series for that case and `order[0][0]` only for a list longer than the series.
* m4. `planner.rs` `list_frames` boxes a `dyn Iterator` per range; a counted loop in either direction is plainer.

## Nothing outside the briefs; the simpler form

Every changed file serves the briefs (the flags' owners in `scripts/settings-owners.txt`, `tokio` `test-util` for the
model's paused clock, the patch's two build lines). `again`, `--four-unacknowledged`, `--forget-acknowledged` and the
link's acknowledged frames are gone (grep: none left in `server/` or `client/`). The server keeps what §4 says it
must: the newest list, one bit a frame, the room check; no simpler form found. The 1 ms poll of the room is the one
cost of the shallow switch (the library tells nothing when its buffer drains), named in `WIRE.md`.

## The spec readings (ORDERED-LIST-BUILD's four)

Each taken reading is the simplest and is kept; they are proposed lines for the page, the owner's to accept. The
opening still rides the dial as today's run and the first list replaces it (`WIRE.md` says so); §3.1 is met by the
list that follows (B3 is its test).

## Fixtures and limits

Server unit fixtures, the model's pretend link (60 frames of 20–200 kB, 1–12.5 MB/s, 10–310 ms), loopback QUIC, the
page's fake session; one cloud container; no browser, no real link, nothing timed.
