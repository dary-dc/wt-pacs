state: done
started: 2026-12-26 18:32 UTC
heartbeat: 2026-12-26 18:47 UTC
by: mLqwNPNJ
outputs: claude/defect-hunt-page-2, ec0c3786c, PR 1020; docs/queue/DEFECT-HUNT-PAGE-2/page.md

## Resume

2026-12-26 18:43 UTC: transport: 4 defects (D1 change during a command's dial dials twice; D2 command's session during first dial's wait left open; D3 failed exact frame strands the exact decoder; D4 crashed exact decoder never respawned), tests on claude/defect-hunt-page-2 under DEFECTS=1, rerun failing here, D1+D3 fixes spot-checked; waiting on view subagent; next: page
2026-12-26 18:33 UTC: 12-22 C1-C4 closed at f85ee6319 (C2/C3 via PR 621 merged, C1 fail() wakes quiet, C4 i % n). Two subagents reading transport and view/paint/viewer in worktrees (tests under DEFECTS=1, not pushed); next: collect, cherry-pick tests onto claude/defect-hunt-page-2, write page in /tmp/wt-ledger docs/queue/DEFECT-HUNT-PAGE-2/page.md
2026-12-26 18:32 UTC: branch claude/defect-hunt-page-2 at f85ee6319 (gather 13); next: check 12-22 C1-C4 and client suspicions at f85ee6319, then read downloader.js/viewer.js/controller.js/paint-worker diffs
2026-12-26 18:32 UTC: claimed. Next: the brief.

## Result

Six defects found in `client/` at `claude/release-gather-13` `f85ee6319`, each with a failing test under `DEFECTS=1` on `claude/defect-hunt-page-2` `ec0c3786c` (draft PR 1020 into `claude/release-gather-13`, tests only, not to merge as is). The list, the 12-22 findings' state, 7 suspicions: `docs/queue/DEFECT-HUNT-PAGE-2/page.md`.
12-22's C1 to C4 are closed at `f85ee6319`; of its client suspicions, the outage's growing `errors`, `consumer.js`'s unsettled `telemetry()` and the WebTransport mid-run cut failed as refused still stand.
Must-fix: a network change during a command's dial dials a second session, one left open (T1); a failed exact frame off a group boundary kills the exact decoder, its wait and every later exact ask never end (T3).
Should-fix: a crashed exact decoder is never respawned (T4); a command's session opened during the first dial's wait is left open (T2).
Low: a context-loss paint error stays on the status line after the restore (P1); a restored context never names its renderer, so telemetry misreports it (P2).
Nothing found painted for the wrong place or marked exact when it is not.
Fixtures: node unit and module suites with stand-in transport, decoders, WebGL2 and status rig; no browser, network or phone; a phone's suspension modelled by its effects, not run.
Gate: `--quick` stops at its WASM prerequisite (log `docs/queue/DEFECT-HUNT-PAGE-2/gate.log`); the 30 node suites it lists pass on `ec0c3786c`; comment budget ok; CI did not run.
For the owner: at a network switch the page can hold two connections, and on a paired view one bad exact decode stops exact frames for good; the review appends T1 to T4's fix rows. No decision is asked.
