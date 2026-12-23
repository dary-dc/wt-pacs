state: started
started: 2026-12-23 07:35 UTC
heartbeat: 2026-12-23 07:38 UTC
by: 2ni8BbQ2
outputs: (none yet)

## Plan

Decided: whether VIEWER-ACROSS-DROPS (PR 721, `claude/viewer-across-drops` at `1ae4e062b`) holds, blind, §Reviews.
Checks, in order: (1) the page's pre-registration commit `b4296c847` precedes every counted run (git log, run 51273372010's
head_sha and time); its §3 edits after that (`ddaf7fde0`) changed no prediction or threshold; (2) the committed rows are what the
page says (18 rounds, cells, seeded order, 1 void) and the artifact matches them; (3) the numbers recomputed from the rows with
`summary.py` and by hand (Chrome 3 s R+2.06 s 3/3; 20 s R+0.35–0.76 s; 11/11 re-asks of four left frames); (4) the claim stays
inside the fixtures (loopback, one macos-26 runner, behaviour only, Safari read as confounded); (5) no arm below its best
(Chrome's cert pinning, Safari's control stall: is it the rig's); (6) the predictions from `downloader.js` read against the code;
(7) the workflow keeps §Rules *CI machines*; nothing outside lab/, docs/, the workflow changed; line-doc size on the merged tree.
Ends "ready to merge: branch, commit" (not merged) or fix rows appended with their reviews.

## Resume

2026-12-23 07:38 UTC: 2026-12-23 07:38 UTC: read page, rows, rig, workflow, downloader; numbers recomputed (match); one blocker forming: the verdict's mechanism vs the server's handshake rows. Next: findings.md in docs/queue/VIEWER-ACROSS-DROPS-REVIEW/, fix row appended, done.
2026-12-23 07:35 UTC: claimed. Next: the brief.

## Result
