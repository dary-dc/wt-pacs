state: done
started: 2026-12-24 06:00 UTC
heartbeat: 2026-12-24 06:05 UTC
by: LX53W8rY
outputs: claude/safari-bitmap-handoff, 4836f5ec9, PR 796

## Resume

2026-12-24 06:04 UTC: 06:40 docs+comments at ac5698dd8. Next: gate --brief --log, line doc, mutants log, PR 796 body, done
2026-12-24 06:03 UTC: 06:25 M1 done at f838f0608 (cells on both paths, shown canvas; resize mutant caught on the hand-off; gate paint step 3.3 s -> 4.4 s). Next: bitmap-hand-off.md §7-§9 and design.md wording (exact, m1, m2 owed), the two comments (m3)
2026-12-24 06:01 UTC: started 06:10: on claude/safari-bitmap-handoff 6468c938e; next M1 (check.html's cell check in-page on both PATHS, read from the shown canvas), then docs, m1–m3
2026-12-24 06:00 UTC: claimed. Next: the brief.

## Result

Done on `claude/safari-bitmap-handoff` `f838f0608`..`4836f5ec9`, draft PR 796 updated (body), not merged; no run on the runners.
M1 (*measured*, Chromium 141 on SwiftShader in this container, DPR 1 and 2): `check.html`'s cell check paints in the page through `start`/`paint` on each of `PATHS` and reads each cell from the shown canvas (`createImageBitmap`), a canvas at another size than the paint's failing the cell; every 1:1 cell equals the reference on both paths. The mutant "the transferred canvas not resized" (`[canvas, screen]` -> `[canvas]`) is caught on the hand-off path ("shown at 300 × 150, painted at 100 × 72"); every other mutant reads as before (the one survivor, the viewport's bound, is the base's). Gate paint step 3.3 s -> 4.4 s, 3 interleaved pairs. No second readback path in `paint-worker.js`: the check no longer goes through `Painter`'s `read` (the viewer check still does).
(2) `bitmap-hand-off.md` §8–§9 and `design.md`: "exact" said as read (Safari's drawing buffer; its screen not readable; the shown canvas checked in Chromium on both paths).
(3) m1: §7's "at the edge" corrected in place with the round-level test, *derived*, now `lab/safari-draws/round_test.py` (review's numbers reproduced to the digit); m2: the runner's path owed to the next run (needs one); m3: both comments.
Fixtures and limits: SwiftShader only, no Safari, no GPU; Safari's screen still read by nothing.
Checked: voi 15/15, paint check, mutants (log in `docs/queue/SAFARI-BITMAP-HANDOFF-FIX/mutants.log`), comment budget ok, line docs within 12 288 bytes on the tree merged onto `claude/release-v0`. The full gate stops at the missing WASM client in this container (`gate.log`).
For the owner: the test now checks the picture the Safari path actually puts on its canvas, at every size, in Chrome's engine; a resize mistake there would now fail. Your choice is unchanged: form B (tip) or form A (`82eddc317`), and whether the restore stays.
