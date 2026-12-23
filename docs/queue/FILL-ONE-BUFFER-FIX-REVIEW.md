state: done
started: 2026-12-23 06:00 UTC
heartbeat: 2026-12-23 06:05 UTC
by: 7G2adExF
outputs: docs/queue/FILL-ONE-BUFFER-FIX-REVIEW/findings.md at 9bb4594c1; reviewed claude/fill-one-buffer cbf03fb32, PR 705

## Resume

2026-12-23 06:01 UTC: 06:05 UTC: diff f78f47dff..cbf03fb32 read (two test files and codecs.md only); next: rerun series-server lib tests default/telemetry/lab-levers in worktree /tmp/claude-0/rev at cbf03fb32, then M4, M5 with FILL-ONE-BUFFER-REVIEW/mutants.sh
2026-12-23 06:00 UTC: claimed. Next: the brief.

## Result

B1 closed, nothing else changed, no blocker: ready to merge: claude/fill-one-buffer, cbf03fb32 (PR 705, draft, not merged).
The new `lab_lever_fill_one_buffer_reaches_a_sessions_fill` builds the pipeline through `Sessions::pipeline` and reads a fill frame:
peak_named 2 without the lever, 1 with it. Mutants redone (measured, 4-vCPU cloud container, lab-levers build): M4 (the link deleted),
M4b (it passes false), M5 (`onto` drops it) each fail it; M3 fails it and the pipeline's test. Unmutated: default 174, telemetry 180,
lab-levers 184 pass. The diff touches two test sites (a test-only `pub(super) fill_stats`) and one codecs line; no product line.
Comment budget ok; line docs within size; `gate.sh --quick --no-browser` stops at its prerequisites (WASM client not built); no CI ran
on cbf03fb32. m1 (the test's doc says "off by default", which it does not assert) for the minors row: findings.md.
The codecs line doc is on the reviewed branch and not changed here (a review pushes nothing to it).
For the owner: the earlier review found that the one-buffer switch could be lost on the way from the server's settings to the disk
reader without any test noticing. The fix adds a test for that link; breaking the link three different ways makes it fail, and
nothing else in the server changed. It is ready to merge into the disk-fills branch.
