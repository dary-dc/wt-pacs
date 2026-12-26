state: started
started: 2026-12-26 21:36 UTC
heartbeat: 2026-12-26 21:40 UTC
by: ntntuCbn
outputs: (none yet)

## Plan

Decided by the brief: a blind read of claude/safari-hold-whose-fault 4aac14df2 (PR 1015) against its brief and §Reviews. Checks, cheapest first:
1. Protocol pushed before the first counted run: commit times of 4b00dfce7 and 528c05043 against the runs' start times (gh api).
2. Pages free of our code: read every file the workflow serves (page, worker, server command, headers) and grep for client/, beat.js, paint-worker, our headers.
3. Positive control held in the same rounds: rows per round, arm order seeded and interleaved.
4. Each verdict recomputed from lab/safari-hold-whose-fault/rows/ (a script, not by eye); mutant readers named and their tests rerun.
5. Scope: claims limited to runner VMs and simulators; STP and iOS 26 verdicts as void/unclear where the rows say so.
6. Nothing outside the brief changed (diff against the base); line-doc size step in a scratch merge onto claude/safari-bitmap-handoff.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file with their reviews (not before 12-27 00:00).

## Resume

2026-12-26 21:40 UTC: 2026-12-26 22:05 UTC: checked protocol timing (pushes before each run), pages and headers (none of ours), rows recomputed (macOS same; iOS 18.6/26.5 three not recomputable from committed shots), mutants (5 of mine survive, no verdict moves), IOSurface sandbox failures in every Safari 27.2 round and none in STP (unreported). Next: design.md/line doc diff, scratch merge size step, findings file, fix row.
2026-12-26 21:36 UTC: 2026-12-26 21:45 UTC: plan pushed (5f23f2c00); reviewing claude/safari-hold-whose-fault tip 25768098a in worktree /tmp/claude-0/rv. Next: protocol timing, pages, rows recomputed, tests and mutants, scope, line-doc size.
2026-12-26 21:36 UTC: claimed. Next: the brief.

## Result
