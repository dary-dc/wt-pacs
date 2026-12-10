state: started
started: 2026-12-10 22:33 UTC
heartbeat: 2026-12-10 22:35 UTC
by: W8QJdeWW
outputs: claude/profiles-of-interest-fix-review 8662d00ff (from claude/profiles-of-interest 29d5356dd: a temporary workflow, lab/host/queue_probe.py and .sh)
## Resume
2026-12-10 22:35 UTC: the fix's diff (1f7207099..29d5356dd) read against the review: B1's limits 1 000 and 1 235 reproduced (40e6 x 0.3 / 12 000; 18e6 x 0.823 / 12 000 = 1 234.5), §10 corrected in place with the old text kept, M1 said, the plain words corrected, nothing else in lab/ changed but the echo server's receive buffer. Pushed 8662d00ff: its workflow runs the test, 12 mutants (6, with and without the argument checks) and one of the test's own change, and three interventions on netem's queue (A: does limit count the delay line, paced below the rate; B: steady overload, the late sojourn at 667 and 1 000; C: a burst from idle). Next: read the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/profiles-of-interest-fix-review), write the findings, remove the temporary files, done.
