# SERVER-WRITE-AHEAD-MODEL-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/server-write-ahead` at `835ac5347` (PR 904, into
`claude/list-bounded`), 2026-12-25, against the pre-fix `e8c5036e5` and the merged release tip `f238db911`.
Theory, plus quinn-proto unit tests; the order a browser accepts streams in is not read (as the page says).

## B1: closed

* **As built (read).** `835ac5347`'s `scripts/patch_crate.sh` applies `requeue-on-priority` to quinn-proto 0.11.19 beside
  `unsent-stream-bytes`; `patched/quinn-proto/build.rs` reruns on both. The patch's `reprioritize` takes a queued stream
  out of the pending heap and pushes it at the new rank; a stream not queued is left, and its next write pushes it at
  `stream.priority`. The server ranks by `uni.set_priority(rank)` after wtransport's `open_uni` (`server.rs:3319`).
* **Measured (rerun here, `tests.md`).** On the crate as patched at `835ac5347`, the review's `header_before_priority.rs`
  now prints the new stream first in both orders, and the fix's `rank_reaches_the_queue.rs` passes. Mutants: the
  requeue patch reversed: both tests show the old stream first with the head written before the rank, and the raise
  case fails on its own (first assertion disabled); the requeue kept but re-pushed at 0: the head-first case fails.
* **The page.** §§ answer, 1–4, items 8, 9, 11, 13, §9, the drawing's caption, the plain prose, `design.md`'s Open
  line and `list-with-a-bound.md` §5 (*Build needed*, arm R) say the order holds only with the patch, that RETURN may
  raise a paused frame, and that the trial merges the release's tip before building R and LR, each row set naming its
  commit. The "Ruled out: a raise" line of the brief falls correctly: a raise now moves the stream.
* **Recomputed.** The depth revert (`9ac4bb5df`, in the release): of the cells with D > 4 only cellular p50 2.15 MB
  moves, A 1 118 → 1 058 ms and L then +16 %, by `table.py`'s formula (derived; checked over all 24 cells). m2's
  sum, 3.59 + 0.86 f s. The A* arm exists in `lab/want-message/run.mjs` (`askDepth: dMin(link)`).
* **Nothing else changed** past the merge: the fix's own commits touch the four docs the brief names, the line doc,
  and two merge follow-ups in tests (`planner.rs`'s helper renamed, `server.rs`'s served port read back) and one
  lab-levers-only filter (`pipeline.rs` `note_ahead`). The merge's conflict resolutions keep the branch's lab keys
  (`wantOnWire`, `sent`) beside the release's side. Option (0) is the simplest form: no new code.
* Server tests on `835ac5347`: default 194 + 7 + 1 + 5 passed, lab-levers 224 + 8 + 1 + 5 passed (4 ignored each).
  Comment budget ok; `docs/lines/transport.md` 12 269 B. Merged in a scratch tree onto `claude/list-bounded` at
  `3bbd4736b`: one conflict, `client/transport/downloader.test.mjs`, and every line doc within 12 288 B.
  `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no WASM build here); CI did not run (PR into
  `claude/list-bounded`, not a release branch).

## Minors (no fix row; for the row that gathers minors)

* **m1 (pre-existing, the release's patch).** quinn-proto's own `requeue_stream_priority` test fails on the crate as
  patched (314 pass, 1 fails): it asserts the upstream rule that a lowered stream's queued send keeps its old rank,
  which the requeue patch deliberately changes. No gate runs quinn-proto's tests. Action: the patch updates that one
  upstream assertion to the new rule the next time it is touched; nothing a reader pays for.
* **m2.** m5 of the first review was taken into the page, which already had it right, but the row it named was not:
  `docs/queue/SERVER-WRITE-AHEAD-MODEL.md`'s Result still says "A reset gives back a stream's unsent bytes" and
  "set_priority does not move a stream already queued", the second now false as built. Correct it there with a dated
  note.
* **m3.** `note_ahead` (lab-levers only) now skips the exact file's frames, so `ahead_unwritten` leaves out the exact's
  read-ahead. Right for the panic it fixes; the lab count's scope should say so where it is read.
* **m4.** PR 904 conflicts with `claude/list-bounded` (now `3bbd4736b`) in one test-file hunk; the merger resolves it.

## Verdict

No blocker. Ready to merge: `claude/server-write-ahead`, `835ac5347` (into `claude/list-bounded`, the test-file hunk
resolved). Not merged here, as the brief says.
