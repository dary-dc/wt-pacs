state: started
started: 2026-12-25 07:57 UTC
heartbeat: 2026-12-25 07:57 UTC
by: rjiBPyXk
outputs: (none yet)

## Plan

Decided: whether `claude/release-gather-8` (PR 873) is ready to merge into `claude/release-v0`.
1. Each of the three merges (861, 862, 869): its second parent is the reviewed commit; `git diff <reviewed> <merge>` and the
   merge against its first parent show only the PR's own change plus the named conflict resolutions (viewer.js, downloader.test.mjs).
2. The commits after the merges (line docs, 97e74926f's log path) change nothing outside their stated purpose.
3. Red without change rerun for one PR (869's downloader test on `2b7610d05` without vs with), plus a mutant.
4. CI's run on the tip read (`gh api actions/runs?branch=claude/release-gather-8`).
5. Simpler form looked for. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-25 07:57 UTC: claimed. Next: the brief.

## Result
