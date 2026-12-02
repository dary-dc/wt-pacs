state: done
started: 2026-12-02 14:26 UTC
heartbeat: 2026-12-02 15:37 UTC
by: 4g5G6vao
outputs: claude/window-refetch-decoding 68826aa42 (claude/eval-release 5d0d454cc merged in, PR 468; test def7c1438 + 2394ce25b, fix 3a9fce739, ARCHITECTURE 9ad3b58ba, line doc 5a06e2bc1, efd0ccb79; from claude/eval-release 8c72c59d5), draft PR 471 into claude/eval-release; rows docs/queue/WINDOW-REFETCH-DECODING/ here
## Resume
Done. Nothing owed by this row; WINDOW-REFETCH-DECODING-REVIEW (already in the table) reviews PR 471 and merges by the rule.
## Result
* m1 fixed: `takenOn` counts a wanted frame itself in hand (`held(i) || held(i - 1)`); the review's probe is a
  `window.test.mjs` test (jumps at 45, 60, 90 ms, 40 ms decodes) that fails on the tip `8c72c59d5` (16, 17 twice) and
  passes here, the jump's want asserted served. Measured, stand-in: node 22, 1x1 frames, n = 50, G = 8, W = 15.
* Mutants (unit tests and the browser rigs): the tip's rule, M4, M5 and the order keeping wire frames caught; **M6, the
  predecessor clause, survives** everything, also 252 probe cells. Theory: it decides only when a window starts
  mid-group at a frame whose unwanted predecessor waits behind a full decoder or a cache read; kept (PR 453's), reviewer's call.
* m2: `docs/ARCHITECTURE.md` names the frame in hand and the cache read. m3: the probe's, not a stall: its stand-in
  pauses every fill at 16, and the tip's refetch of 16 put a fill there; on the branch 24..31 arrive.
* Timed, interleaved (run.sh unchanged, ABBA, 2-4 rounds a cell): identical at 300 and 100 ms dwell; a tie at 50 ms
  dwell with 60 ms decodes; at 150 ms decodes the branch sends 75 frames against 84 and waits 0.28 s less a visit
  (forward -0.40 s, backward +0.11 s, every round). The backward cost traced: both arms re-ask group 32's tail already
  in the view's store; the tip's own refetch interrupts that run, so its next group starts ~110 ms sooner. Not this
  change's cost; the shared overfetch is WINDOW-V0's subject. Gate `--quick` OK in 725 s (26 skips by name).
* For the owner: scrolling into frames that have arrived but are still decoding no longer asks the server for that
  group's first frames again. The test fails on the old code; four of five deliberate breakages are caught, the fifth is
  an older clause no test reaches. Fast scrolling with slow decoding: 10 fewer frames and 0.28 s less waiting per pass.
