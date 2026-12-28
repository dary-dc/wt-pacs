# RELAY-BYTES-AS-THEY-LAND-REVIEW: findings (2026-12-28, blind)

Reviewed `claude/relay-bytes-as-they-land` at `21389c6573` (draft PR 1085 into `claude/iphone-scheme-check-stall`, which
it already contains: tip `524dc72cff`). The reviewer wrote none of the work (row by 3g8Jwaib).

## Checked

* **Tests (measured, this container).** `cargo test -p loopback-relay` in `lab/`: 4 of 4 pass.
* **Mutants redone.** `whole-envelope.patch` applied: the three new tests fail (`a_frame_reaches_the_page_before_it_is_whole`,
  `frames_never_interleave_on_the_socket`, `a_frame_cut_short_closes_the_socket`). Each 64 KiB queued as its own outbox
  item (the reviewer's own build of the author's second mutant): the interleave test fails, and the before-whole test too.
  The cut-short check turned off (`if false && ...`): its test fails, the other three pass.
* **Frames never interleave (read).** `write_to_page` takes one outbox item and drains its channel until the reader
  drops the sender (the end of that frame's loop iteration or an early return) before it takes the next. So one frame's
  messages are never split by another's. The order is the order the heads were read.
* **Protocol before the run.** Protocol `d39e691fbe` 00:36 and its amendment `2739a57a5e` 00:37 UTC. Run 52198496693 was
  created 00:56 UTC at `ea28b7ced0` and succeeded.
* **Arms as the protocol says.** The seeded order `random.Random(20261228 + pair).shuffle(["with","without"])` reproduces
  all 24 visits' arms in the log file names. The workflow builds *without* from the patch and reverts it. It is triggered
  by a push to the row's own branch only, has `contents: read`, no secret, and actions pinned by commit.
* **Logs mark the head.** At `ea28b7ced` both arms log `from the server: frame` at the head, so `slow_frames.py` and
  `closes.py` measure from the head to the last byte sent to the page, as the doc says.
* **Counts recomputed from `rows.jsonl` and the relay logs** (the reviewer's own parse, then the author's scripts):
  * Short visits (under 56): with 1 of 12 (visit 19: 3 frames), without 1 of 12 (visit 20: 41).
  * Sessions: 24 and 22. Closed with a frame in flight: 12 and 10.
  * Frames over 3 s, head to page: 8 (3.1 to 17.3 s, 7 of them in visit 19) and 1 (3.5 s).
  * Full visits took 22 to 47 s.
  * Smoothed RTT from `path.jsonl`: visit 19 median 111 ms, max 2.38 s; visit 20 median 65 ms, max 3.15 s; the other 22
    visits max 0.57 s.
  * Bytes sent over bytes the shell carried: visit 19 30.9 / 29.2 = 1.06×, visit 20 66.0 / 57.9 = 1.14×.
  * Every figure in the evidence file's table and bullets matches.
* **Claim inside its fixtures.** The verdict is scoped to the iOS 27.2 simulator on one runner, 24 visits, one saturation
  episode, behaviour only. Outcome G and the refuted P4 follow from the counts. The earlier verdict is corrected in place.
* **Nothing outside the brief changed.** The diff touches only the relay, its patch, the paired loop in `named-link.sh`,
  its table script, the new workflow, the evidence page with its run folder, and the line doc.
  * Comment budget: OK. Line docs: all within 12 288 bytes on the branch, which already holds its target.
  * Gate: `--quick --no-browser --parts lab` OK in 177 s (log `gate.log`). It skipped two tests: the fetch rate test
    (pydicom, numpy, FFmpeg absent) and the link-profile namespace test (no root).
  * The full gate was not run: it needs wasm-pack, absent here. CI's gate does not run on this base.

## Blockers

None.

## Minors (for the row that gathers them; no fix row for these alone)

* **m1 (theory, not measured).** `frames` now awaits a place in the 64-item outbox *before* it reads a frame's body.
  * With 63 items queued behind one slow frame, the next frame's stream is no longer read. The old code read the whole
    envelope before it waited, so its stream always drained.
  * The doc's sentence "a frame queued behind another is still read into memory as before, so its unread bytes do not
    hold the connection's receive window" and the comment above `frames` hold only up to that bound. Say so in that
    sentence and that comment.
  * No run here approached it: a session asks for a 56-frame fill plus a few single frames.
* **m2 (behaviour, read).** A FoD reply from the server now waits behind a frame whose bytes are still arriving, because
  the writer drains a frame before it takes the next item. Before, frames entered the outbox only when whole, so the
  reply could go first.
  * The rule's text ("one frame at a time on the page's socket") does not say this. Name it in §The relay's rule, or
    state that the page does not need the reply sooner.

ready to merge: claude/relay-bytes-as-they-land, 21389c6573
