state: done
started: 2026-12-26 07:44 UTC
heartbeat: 2026-12-26 07:59 UTC
by: BktNqfkJ
outputs: claude/work-ledger docs/queue/CONTROLLER-CANDIDATE-TESTS-REVIEW/; reviewed claude/controller-candidate-tests e526f0f5a, PR 973

## Resume

2026-12-26 07:49 UTC: 08:12 findings pushed (no blocker, m1-m4, n1); next: read CI gate (product) on e526f0f5a run 51916960306, then done
2026-12-26 07:47 UTC: 08:05 verdicts recomputed (match), summary.py 6 mutants caught, Q server = C server + controller only; candidate build at /tmp/wt-cand running; CI run 51916960306 in progress; next: findings.md on ledger, read CI
2026-12-26 07:45 UTC: 07:55 read: predictions match K3 (§6) words, protocol 3f1f12c1b before counted run 07:06, verdicts recomputed from 216 rows (all match; K0 range 38-43 not 41-43); next: build candidate 75e913092 and rerun K1 Q,C a few rounds to check the build, then findings.md
2026-12-26 07:44 UTC: claimed 07:45; reviewing claude/controller-candidate-tests e526f0f5a (PR 973): protocol vs K3 words, rows recompute, candidate build, ceiling
2026-12-26 07:44 UTC: claimed. Next: the brief.

## Result

No blocker. The verdict stands: K3 is missed. The 1 % random-loss cell decides it on its own: the candidate fills in 3.3 × the lossless time, and the limit is 1.5.
The predictions are K3's own words from CONTROLLER-DECISION §6. The protocol was pushed at 3f1f12c1b (06:49), before the first counted row (07:06). It reads "line rate" as this host's lossless fill, and says so in advance.
Each verdict was recomputed from the 216 rows by a script written here (in this row's folder), and every one matches. summary.py prints the committed summary byte for byte, and six mutants of its K3 rules each fail a test.
The candidate's server is C's server plus the controller and nothing else. It was rebuilt here from 75e913092 with lab-levers, and its ten tests pass. Its slow K1 visits are the mode its own design page predicts, so it did not lose to its build.
CI on e526f0f5a (run 51916960306) is green: gate (lab), gate (product), deploy, parts. K3 does not hold, so no K4 row is owed.
Minors m1–m4 and observation n1 are in docs/queue/CONTROLLER-CANDIDATE-TESTS-REVIEW/findings.md:
- m1: the rows carry no binary identity.
- m2: two causes are written as measured. One is the P50 explanation and the "too short for 0.23 %" sentence. P50's link is faster than the host's ceiling, so label both as theory and scope design.md T1 to this host.
- m3: K0 is 38–43 Mbit/s, not 41–43.
- m4: a push time, and the pilot's rows not kept.
ready to merge: claude/controller-candidate-tests, e526f0f5a
