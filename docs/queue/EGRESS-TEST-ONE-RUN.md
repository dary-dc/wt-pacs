state: started
started: 2026-12-10 17:30 UTC
heartbeat: 2026-12-10 17:42 UTC
by: 1sTsgToK
outputs: claude/egress-test-one-run (from claude/release-v0 95c78e0e9)
## Resume
2026-12-10 17:30 UTC: claimed (docs/queue-2026-12-09.md: HOST-OUTAGE and RANKED-DEEP-CAUSE running; H3-HOST-RUN-FIX-REVIEW taken at 17:18 by another worker; TRANSFER-ARMS-PLAN-REVIEW's input `claude/transfer-arms-plan` moved at 17:14, under 20 minutes; this row the first due). Next: push `claude/egress-test-one-run` 83a23f600 (the test's lock, pid-file refusal and no-route printout, a temporary workflow and check script), read the runner's run, remove the temporary files, finish.
2026-12-10 17:34 UTC: run 48604974803 at 83a23f600: alone, two at once and the pid-file refusal ok; the no-route printout missed (the route outlives `ip netns del` while a process holds the namespace) and a run right after a failed one was refused (a child kept the lock fd). b8283869c: `flock -o`, the printout on every failure. Next: read the run at b8283869c (`gh api "repos/dary-dc/wt-pacs/actions/runs?branch=claude/egress-test-one-run"`), then remove the temporary workflow and check script, keep copies in docs/queue/EGRESS-TEST-ONE-RUN/.
2026-12-10 17:42 UTC: run 48605416878 at b8283869c: every check ok, mutants "no lock", "no pid-file refusal", "no printout" killed; "children keep the lock" (no `-o`) survived, its race intermittent. 293e7a0cd adds a deterministic check (a run killed outright: the next must be refused for the pending deadline, not by the lock); run 48606954915. Next: read it, remove the temporary files, finish.
## Result
