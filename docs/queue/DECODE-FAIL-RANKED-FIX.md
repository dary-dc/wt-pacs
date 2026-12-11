state: done
started: 2026-12-11 04:14 UTC
heartbeat: 2026-12-11 04:43 UTC
by: 38r3NFdB
outputs: claude/decode-fail-ranked 0a2d2bd86 (from 6335e5a41): client/transport/downloader.js (forgetEnded), two tests in client/transport/downloader.test.mjs, docs/adr/stream-shape.md §Decode failures under ranked streams corrected in place, docs/lines/release.md. No PR (the brief names none).
## Resume
2026-12-11 04:43 UTC: done. Next: DECODE-FAIL-RANKED-FIX-REVIEW.
2026-12-11 04:28 UTC: gate re-running (prerequisites fetched; pre-existing personal paths in lab/frame-size-scale/run.sh neutralized locally, not committed; xxhash installed).
2026-12-11 04:22 UTC: gate running on 0a2d2bd86 (the WASM client built here first: wasm32 target and wasm-pack installed). A resume re-runs scripts/gate.sh in a worktree of claude/decode-fail-ranked.
2026-12-11 04:18 UTC: fix, tests and ADR correction pushed (0a2d2bd86). Next: the gate (worktree /home/user/dfr-fix; `scripts/gate.sh`), then done. A resume re-runs the gate on the branch head.
2026-12-11 04:14 UTC: claimed. Next: read the fix at claude/decode-fail-ranked 6335e5a41 and the review's probe; write the probe as a test, then the fix for B1, m1's test, the ADR sentence, the gate.

## The fix

A frame `forgetEnded()` keeps because a later frame of its group is in hand (`waitedOn`) now has its priority set to
`ask`: it is an owed ask. So `resume()` and `recycle()` re-ask it (`reaskOwed()`), `resume()` no longer returns early
while it is the only frame owed, `watch()` counts it for the stall, and re-dials that run out fail it as lost. A frame
nothing waits on is still forgotten. Seven changed lines in `downloader.js`.

**The price (*theory*, not measured)**: while the kept frame is on the wire it counts against the ask depth and defers
the next run (`serveWant` issues a run only when nothing is owed), for as long as one frame the server already wrote
takes to land. One stream (P) never keeps a frame, so nothing changes there. The relay intervention is the review's
(`lab/decode-fail-ranked/run.sh`, 15 rounds); not re-run here.

## Tests (*measured*, node, the test's stand-in transport and decoders)

* `aFrameKeptForItsSuccessorIsAskedAfterAResume`: the review's probe (want 0-15 as one run; 0, 1, 3 land; a jump to
  48-55; 48 lands; the session closes before 2; survival on), for 1 and 3 decoders, the consumer acking each decode.
  Checks: the resumed session asks 2; no frame fails; after a scroll back over 0-15 every frame of 0-15 is decoded.
  On `6335e5a41`: 4 checks fail (2 not asked; 1 decoder decodes 0, 1 only of 0-15; 3 decoders miss 2-7), as the review
  found. On the fix: pass.
* `anEndedFrameNothingWaitsOnIsAskedAgain` (m1): 0, 1 of a 0-15 run land, a jump ends it, a want back runs the group
  again (`[[0,15],[0,15]]`).
* **Mutants** (each run on the whole suite): kept but not owed (= `6335e5a41`): 5 checks fail; nothing kept (the tree
  before the fix): 7 fail, the earlier row's test among them; `waitedOn` always true: m1's test fails (and 3 checks of
  "a want's order and its replacement").
* **m1 not reproduced as stated**: `waitedOn = () => true` on `6335e5a41`'s own suite fails 3 checks here (the
  replaced-want test), not 0; the new test covers the branch directly either way.
* **Gate**: `scripts/gate.sh --quick` green on `0a2d2bd86`. The full gate ran green up to the decoders' rebuild, which
  needs a Docker daemon this container lacks; `--quick` skips it and the three absence checks. Skipped too (its recap):
  every step needing the ingest build, the DICOM data, Mesa lavapipe, Xvfb, nginx or Firefox. Needed here: the WASM
  client built, the decoder vendor and xxh3 fetched, `xxhash` installed, and `lab/frame-size-scale/run.sh`'s personal
  paths neutralized locally, not committed (pre-existing, inherited from `claude/frame-size-scale`, as the row noted).

**Fixtures and limits**: unit tests only, on a stand-in transport and stand-in decoders; groups of 8, 64 frames; no
browser, no relay, no real link, no phone, not the lab host.

## Result

1. B1 closed: a frame kept for its successor is owed as an ask, so a resumed or recycled session asks it again; the
   review's probe passes as a test with 1 and 3 decoders, and fails on `6335e5a41`.
2. m1 closed by a test of the forgetting branch; its "passes the whole suite" not reproduced (3 checks fail here).
3. The ADR's sentence struck and corrected in place; the price of the fix stated as theory.
4. Gate `--quick` green; what it skipped is listed above.

**For the owner, in plain words**: the first fix made the viewer wait for a frame it knew was coming, but if the
connection dropped while that frame was travelling, nobody asked for it again and part of the series silently never
appeared. Now that frame counts as "still owed", exactly like a frame the viewer asked for directly, so a new connection
asks for it again and, if every reconnection fails, the viewer is told by name. The cost is small in theory: while that
one frame is in flight, the next batch request waits for it. The independent review comes next.
