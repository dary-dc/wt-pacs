state: done
started: 2026-12-23 07:35 UTC
heartbeat: 2026-12-23 07:39 UTC
by: 2ni8BbQ2
outputs: findings docs/queue/VIEWER-ACROSS-DROPS-REVIEW/findings.md at 9380b9db7 on claude/work-ledger; reviewed claude/viewer-across-drops 1ae4e062b, PR 721 (not merged)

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

done, one blocker. Read `claude/viewer-across-drops` at `1ae4e062b` (PR 721), its page, rig, workflow and runs; findings `docs/queue/VIEWER-ACROSS-DROPS-REVIEW/findings.md`.
Holds: the page was pushed (`b4296c847`, 06:47) before the counted run (51273372010, 07:11 at `d4ad37cc7`), with no prediction or threshold changed after it; the 18 rows match the page; every number recomputes from `rows.jsonl` and `server.log`; the decision (b) stands on Chrome's R+2.06 s, 3 of 3; the workflow keeps the CI rule; line doc at 12 288 bytes, comment budget ok.
B1: the verdict's mechanism (a dial held while the path was gone) is not what the rows show. In 4 of 5 counted `removed-3s` rounds a handshake reached the server at R+0.16–0.95 s and the client refused it (`error 46`, i.e. certificate_unknown, or `aborted by peer`). The serving asks came about 1.1 s later, which fits a failed dial plus `redialMs` (derived). The `error 46` lines were not reported.
Actions: VIEWER-ACROSS-DROPS-FIX (the page corrected in place, no run) and its review appended; an addendum to REDIAL-AFTER-DROP-FIX's brief: read the client's own trace of each dial before choosing a fix. Minors m1–m3 are in the findings.
Not run: `scripts/gate.sh` (no WASM pkg in this container; the change is lab/, docs/ and one workflow). The line doc was not edited: the branch is not this row's.
Owner: the measurement is sound and the reconnect does need work. Our reading of why was off, though. The connection attempt does get through when the network returns, but the browser rejects it, and a one-second wait follows. That changes which fix to try first.
