# ASK-DEPTH-BY-LINK-REVIEW: findings (2026-12-24, blind)

Read: PR 839, `claude/ask-depth-by-link` `c8e60fe99` (code, test, `docs/client/evidence/ask-depth-by-link.md`), and the rig
and rows on `claude/ask-depth-by-link-metrics` `1fcb02e50` (`lab/want-message/rows/ask-depth*.jsonl`).

## The server's bound and the control stream's credit (attacked first)

* **The bound holds as code, untested.** `askDepth()` clamps to `Math.min(16, …)`. The server reads asks into a
  channel of `ASKS_AHEAD` 8 (`server/src/transport/server.rs` `serve`) and the planner holds up to 8 in hand, one of them
  the frame served (`planner.rs` `next`), so about 16 asks are taken before `read_asks` blocks on `tx.send` and the
  control stream backs up (read from the code, not measured). The page's "16 is what the server takes" is right.
  **Mutant:** the clamp raised to 64 passes every test of `downloader.test.mjs`: nothing pins it (M1).
* **The credit is not reached (derived).** The rows' control messages are 37 B each (1 295 B for 35 on a SCROLL), so 16
  owed asks are about 600 B on the control stream; a backed-up reader delays later messages, it drops none.
* **The depth does reach the bound:** 16 on all four big r150 SCROLL visits at L (rows, recomputed).

## Do 2.15 MB frames move

Yes, on this rig: every big visit completed (16 of 16), SCROLL 50 of 50 frames each, `framesTwice` 0, waits L/A4 0.993
(DOWN) and 1.007 (SCROLL), recomputed from the rows. **But (B1, derived):** the wire has no per-ask cancel (`FodMsg` has
`request_frame`, `stream_frames`, `end_stream`, `frame_error`) and the planner serves asks first in, first out, so a jump
asked while 16 big frames are owed waits behind up to 15 of them: 15 × 2.1 MB × 8 / 20 Mbit/s ≈ 12.6 s before its frame
starts, against about 2.5 s at depth 4. The rig has no cell that jumps while the depth is 16, so this is not measured.

## Measurement

* Pre-registered `6bd7f9a6e` pushed 22:04:54 UTC (the branch's push events); the first counted row 22:05:09. Rows are what
  the page says (6 cells × 2 arms × 4 rounds, alternating order). Every median and ratio of the page's table recomputed
  from `ask-depth.jsonl`: equal to the ms. VOID handling as pre-registered. Calibration kept out of the count.
* The measured downloader (`ab59b66af`) differs from the PR's `c8e60fe99` only by `claude/release-v0`'s `connect()` change.
* **m1** Bytes sent for each byte needed are not quoted (the owner's rule). From the rows' `written`/`arrivals`: 1.00 on
  every cell but big r150 DOWN, 1.13 at A4 (all four) and 1.13–1.20 at L (1.20 at depth 7); frames written and not
  arrived at the visit's end, so in flight or dropped, not told apart.

## Code

* `theAskDepthFollowsTheLink` passes; its mutant (depth fixed at 4) fails it: redone. Comment budget ok. Controller
  83/83, consumer ok. Nothing outside the brief changed (`controller.js` and `consumer.js` carry the telemetry field and
  the lab key's text only). The simpler form (from goodput) was tried and measured to fail (calibration, depth 5).
* `scripts/gate.sh --quick` stops at prerequisites here (no WASM build in this container; installing it is not this
  row's); no CI runs on this branch (not `claude/release-*`). `merge-tree` onto `claude/release-v0`: clean, 0 behind.
* **m2** `docs/ARCHITECTURE.md` names the branch (`built on claude/ask-depth-by-link`), which stops being true at merge.

## Verdict

**Not ready to merge.** B1 is the page's own "overshoot to 16", now with its cost to a jump derived; it is owned by
ASK-DEPTH-BY-LINK-FIX (its rule "big's depth over 5" rules out the overshoot and its JUMP-after-SCROLL cell measures
the cost), so no new fix row: its brief is amended with M1 (a test that pins 16) and m1 (bytes sent per byte needed in the
rerun). m2 to the end-of-file minors.
