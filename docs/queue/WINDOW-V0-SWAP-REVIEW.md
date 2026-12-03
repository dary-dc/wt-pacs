state: done
started: 2026-12-02 19:46 UTC
heartbeat: 2026-12-02 20:09 UTC
by: SAGqoKeD
outputs: PR 472 merged --no-ff into claude/eval-release d5def12b7 (from f939a78bf); line doc dbc5f135b on
  claude/window-v0-swap; findings in PR 472's body, section Review

## Resume

Done. Nothing left. RELEASE-ASKS-FIRST-REVIEW did not wait for this.

## Result

* **No blocker; PR 472 merged** `--no-ff` into `claude/eval-release` (`d5def12b7`). Docs and `lab/window-v0/` only.
* §12.6's rule read as written on §12.14's rows. Rule 1 fails on J1 (LTE ×3.51, LOSS ×4.59) under either reading of
  the A/A floor; rule 2 holds on J3 (×0.73, ×0.57). The summary re-made from the 650 rows matches byte for byte (measured).
* PR 468's fix after the timed `dd17e31d8` is inert where the store keeps the frame (`write` sets `pending` before
  returning), so the refusal stands (derived from the code).
* Full gate OK in 937 s on the merged tree (docker rebuild and absence checks included). Skipped: the native painter
  and window, stacks end to end, cross-codec and Firefox, and nginx.
* Minors m1-m4 in PR 472's body. m1: "neither happened in the 632 visits" is derived, not shown by the rows. m2: one
  §12.14 cell is off the summary by 2 ms. m3: the rock is not timed. m4: the body's Generated-by footer is removed.
* Fixtures/limits: `dbts_b1-q8-g8` and `dbts_c1-q8-g8-cut` views only, one 4-vCPU container, SwiftShader, software
  decode, a userspace relay, no phone, Firefox or real link; nothing re-timed by this review.
* No owner decision.

*For the owner:* I checked the decision not to make "download ahead" the release's default, and it holds. The pass mark was
written before the test. The test's numbers, recomputed from the raw rows, show that a far jump while frames are still
being sent ahead is 3.5 to 4.6 times slower on the simulated mobile and lossy links. That breaks "nothing may get
slower", however the noise allowance is read. The bug fix that landed after the timing only matters when the browser's
storage refuses a frame, so it cannot change this. The switch stays in the release, off, for the later link work.
The timing notes are now in the release too.
