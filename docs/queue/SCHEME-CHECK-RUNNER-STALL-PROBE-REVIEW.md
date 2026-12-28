state: done
started: 2026-12-28 03:26 UTC
heartbeat: 2026-12-28 03:32 UTC
by: JMXB2YB9
outputs: review of claude/iphone-scheme-check-stall 2b001fe80b, PR 1084; findings bd9b55a1cd

## Resume

2026-12-28 03:28 UTC: addendum 253844e2ab pushed 02:43:13 before run's push 02:47:31; all 11 windows' figures recomputed independently, match; server/ untouched. Next: source claim, gate, findings, done
2026-12-28 03:26 UTC: claimed; plan: check addendum before run, recompute probe lateness vs path.jsonl gaps, check server/ untouched, verdict
2026-12-28 03:26 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/iphone-scheme-check-stall, 2b001fe80b (PR 1084, into claude/iphone-named-buffer-link); not merged.
Protocol 253844e2ab pushed 02:43:13 UTC, before run 52212068537's push at bdca38b44 (02:47:31).
Every figure recomputed by an independent script from probe.log and path.jsonl: 1 579 wakes, 3.6 a second, median 153 ms late, past due 76 %; the rule's call in all 11 windows (runner 3, server 8), past due 88 to 98 % in 9 of 11; rows' probe_stall_s as written.
Source claim read and confirmed (#[tokio::main]; the sampler's relative sleep, a blocking append). Nothing in server/ changed.
Gate --quick --no-browser --parts lab OK on the scratch merge onto claude/iphone-named-buffer-link; line doc 12 285 of 12 288 bytes; product, native and browser steps not run here; CI's gate did not run.
Minors m1 to m5 (wording; no fix row): the verdict should say "server by the rule fixed before the run, held provisional", not just "unsettled"; the prediction's fate; the p90 676 ms "outside" definition; the probe's own lateness unexplained (macOS throttling is a theory), to be watched in SCHEME-CHECK-SERVER-TICK; probe_windows.py not runnable with -I (documented).
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner, loopback relay, one run of 5 visits; behaviour only, no iPhone's time.
Findings: docs/queue/SCHEME-CHECK-RUNNER-STALL-PROBE-REVIEW/findings.md.
For the owner: we checked the timer experiment's work from its raw logs and got the same numbers. Its conclusion is fair: on this test machine the timer was itself late most of the time, so it can't tell us whether the machine or our server causes the slow moments. The next row's timer inside the server will decide it. Nothing needs changing in the server yet.
