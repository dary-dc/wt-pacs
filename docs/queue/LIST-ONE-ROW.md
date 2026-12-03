state: done
started: 2026-12-03 12:50 UTC
heartbeat: 2026-12-03 13:09 UTC
by: B3ErzgcG
outputs: claude/list-one-row 1443db310 (5 commits on claude/eval-release c5b811b9b); PR not opened (refused here): body docs/queue/LIST-ONE-ROW/pr-body.md
## Resume
Done. Owed by someone who can: open the draft PR from claude/list-one-row into main with the body in docs/queue/LIST-ONE-ROW/pr-body.md,
title "The list at /: one row a study" (this session's gh api POST .../pulls was refused by the permission layer). Never merged by a row.
## Result
* client/viewer/list.js: rowsOf groups the host's ids by metadata. An exact series named by AV1 views (exactSeries) is one row: its id,
  modality, frames, size, and links in words: "AV1 view" (or "single frames" / "groups of 8" where both), "exact series" and
  "resolution preview" (?delivery=exact|level through the first view; the level found by pair.js deliveryOf AND resolutionPreview).
  A level series is never a row; a lone series, an orphan view, a malformed view keep their own row as before.
* Tests: list.test.mjs (new, in the gate), 16 mutants each failing it (one survivor first, a test added). series-check.mjs serves a
  study (exact, level by level-series.mjs, two metadata-only views): one row with four links; its exact link fills 4/4 exact and its
  resolution-preview link on a 70 px canvas delivers the level series and ends exact; the parent's list.js and a misspelt link fail it.
* Gate: scripts/gate.sh --quick on 1443db310, GATE OK in 598 s; skipped by name: ingest build, numpy/pydicom, native, Firefox,
  check_equivalence --local (no nginx). Fixtures: the contract's grey frame 160x160, 4-5 frames a series, loopback, headless Chromium on
  SwiftShader, one 4-core container. Not run: a real AV1 view opened from the list (the review's), a phone, a GPU, a real link. Not timed:
  the list is not on a frame's path.
* Plain words: the list showed every file, so one breast volume appeared four times. It now reads what each series' metadata already says
  (which exact series a view was made from, which series is a resolution preview) and folds them into one row a study, with a link for
  each way to open it, in words. Anything not part of such a study keeps its row. Only the list page changed.
