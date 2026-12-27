state: done
started: 2026-12-27 22:03 UTC
heartbeat: 2026-12-27 22:07 UTC
by: n9PHmkXu
outputs: docs/queue/APP-DEATH-ON-THE-PORT-CAUSE-REVIEW/findings.md; reviewed claude/app-death-on-the-port fd7c441c6, PR 1079

## Resume

2026-12-27 22:03 UTC: claimed. Next: the brief.

## Result

No blocker. ready to merge: claude/app-death-on-the-port, fd7c441c6 (PR 1079 into claude/route-a-app-shared-memory; not merged, as the brief says).
Checked blind: the protocol b176d9cc5 is the parent of the run's commit 54e7c4454 (run 52174132949, a push run made after both); the artifact's rows.jsonl, all-visits.txt and device.txt match the committed ones byte for byte; no death file and no crash file in it.
The count, recomputed from the rows: 40 of 40 alive (same pid at start and end, no crash line); 20 stock-133 visits falling to the port, 56 of 56 exact each; 10 snapshot-162 fills, 56 of 56 each; 10 on demand, 3 of 3 each; the seeded order reproduced. The main log has no FATAL EXCEPTION and no data_app_crash; the self-sent signals are another app's. (53/54)^40 = 0.47 recomputes.
links.sh's new capture, run against a stub adb: it writes that pid's lines only when the process is gone or changed or a crash line exists, and nothing for a live visit.
Gate parts on a scratch merge onto the base tip (clean): comment budget and line-doc sizes ok; link and personal-path failures are the base's, not this PR's. The full gate was not run here; CI's gate does not run on this base.
Minors m1 to m3 in docs/queue/APP-DEATH-ON-THE-PORT-CAUSE-REVIEW/findings.md. m2: run 2's own log shows an uncaught Java exception in the app's process (DropBox data_app_crash, the renderer alive), not a native crash; Android's DropBox keeps its stack, a possible second capture.
No line doc changed: this review has no branch of its own, and docs/lines/app.md already states the verdict.
In plain words: the check that the app's one crash did not come back holds up. All 40 tries were redone from the saved records and none crashed. The new crash logging works on a simulated crash. The branch can be merged.
