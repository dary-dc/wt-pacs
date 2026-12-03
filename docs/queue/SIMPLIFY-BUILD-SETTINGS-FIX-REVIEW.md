state: done
started: 
heartbeat: 2026-12-03 03:25 UTC
by: mHXgcKHx
outputs: claude/eval-release 0255f610c (merge of PR 461, --no-ff), a091d5244 (two leftover lines), b390ad038 (line doc); PR 461 merged (GitHub marked it so on the push); findings in docs/queue/SIMPLIFY-BUILD-SETTINGS-FIX-REVIEW/pr-body-section.md, gate log beside it
## Resume
Done. Owed, by anyone allowed to edit PR bodies: append pr-body-section.md to PR 461's body (this session's PATCH of the
body was refused by its permission layer, as was a comment); nothing else.
## Result
* Re-read PR 461's resolution only (tip ca3383225 -> head ef564612b, 33 files, +220 -401): the tip's one view, window
  v0, the three deliveries, the level series, the metrics panel and the ws client kept; each removal is the old code at
  its default (derived, line by line). No URL setting the README, the demo or the tip uses is in levers.js's REMOVED.
* Blockers: none. Nits n1 (client/README.md still said a >10-bit AV1 payload tries WebCodecs) and n2 (the removed
  preview's orphan comment in consumer.js), both from the PR before the fix: fixed after the merge, a091d5244.
* Full gate on the merged tree: GATE OK in 835 s (measured), decoders rebuilt in Docker; skipped by name: ingest builds,
  lavapipe/Xvfb, stacks end to end, cross-codec/Firefox, nginx. Merged --no-ff at 0255f610c; PR 450 still open.
* Fixtures and limits: the gate's synthetic contract frames and smoke bundle, headless Chromium on SwiftShader, one cloud
  container; no DBT, ultrasound, phone, link or Firefox. Not re-timed: the fix's 20 ABBA rounds (a tie) were on this tree.
* In plain words: PR 461 deletes old experiment switches. I re-read how it was combined with today's release, checked
  that every switch the demo and the instructions use still works, ran the whole gate, and merged it into the release;
  two leftover sentences about the deleted code were corrected. Owner decisions: none.
