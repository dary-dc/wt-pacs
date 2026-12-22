state: started
started: 2026-12-22 18:26 UTC
heartbeat: 2026-12-22 18:30 UTC
by: mu4iq2SF
outputs: claude/replaced-decoder-group

## Resume

2026-12-22 18:30 UTC: 2026-12-22 18:30 UTC: branch claude/replaced-decoder-group at release-v0 524e57ed0. Plan: a decode failing mid-group replaces its decoder (replace), and again() re-asks the group's earlier frames from the keyframe, once a group; tests (i) crash after frame 0 acked, (ii) a mid-group failure, plus no-loop. Next: tests in downloader.test.mjs, then fix.
2026-12-22 18:26 UTC: claimed. Next: the brief.

## Result
