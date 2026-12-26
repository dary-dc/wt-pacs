state: done
started: 2026-12-26 21:36 UTC
heartbeat: 2026-12-26 21:42 UTC
by: ntntuCbn
outputs: docs/queue/SAFARI-HOLD-WITHOUT-OUR-CODE-REVIEW/findings.md (55cb544d1); reviewed claude/safari-hold-whose-fault 25768098a, PR 1015; fix rows appended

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

Fix rows: one blocker (B1), on §5.1's reading and §6's report; the verdict "the fault is not ours" holds. Not merged. Reviewed claude/safari-hold-whose-fault 25768098a (PR 1015): docs/queue/SAFARI-HOLD-WITHOUT-OUR-CODE-REVIEW/findings.md.
Held up: each protocol pushed before its run (branch activity against the runs' times); the pages fetch only their own files, served by Python's server with no header of ours; the control held 3 of 3 on both images, interleaved; every macOS and iOS 18.5 verdict recomputed from the rows.
B1 (measured, from the committed logs): every Safari 27.2 round, control included, logs the web content process refused an IOSurface ("likely sandbox violation"), 3 to 400 lines a round on both images; no Technology Preview round does (0 of 9). §5.1 reads the Preview's clean rounds as a likely WebKit fix without weighing this rival (a condition of the virtual machine), §6's report omits it, and where-safari-holds-the-asks.md §14 (2) says "macos-26 only", which these rows contradict.
Minors m1 to m6: a wrong Safari build number for macos-26 in §4; 16 rounds where the rows hold 15; two iOS three.js verdicts that cannot be recomputed from the committed shots; 6 of 11 reviewer mutants survive (no verdict moves); the Preview's control lag growing to 0.9 s; a stack sample that includes an earlier round's process.
Appended: SAFARI-HOLD-WITHOUT-OUR-CODE-FIX (no new run) and its review, not before 12-27 00:00. The gate stops at its prerequisites in this container (WASM client not built); no CI ran on 25768098a. The line doc is unchanged: this review pushes nothing to the reviewed branch.
Plain words: the test is sound. A page with none of our code freezes Safari the way ours does, so the fault is not ours. But on these test machines, every Safari that froze also logged that it was refused a graphics buffer, and the preview build that did not freeze never logged it. So "Apple already fixed it" is one reading among two, and the bug report has to mention the refusal before anyone files it.
Owner: nothing new; filing §6's report should wait for the fix.
