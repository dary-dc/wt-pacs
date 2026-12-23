state: done
started: 2026-12-23 05:58 UTC
heartbeat: 2026-12-23 06:03 UTC
by: 1dDV5mf9
outputs: docs/queue/DATA-CHANNEL-SWITCH-REVIEW/findings.md; reviewed claude/data-channel-switch 92de2c1c5, PR 713

## Plan

Decides: whether PR 713 (`claude/data-channel-switch` 92de2c1c5) stands as the evidence that a restarted data channel keeps its association across the emulator's switch, or what fix rows it needs.
Checks, simplest first: (1) the page's commit precedes run 51254030398's start; (2) the committed rows are the run's artifact and what the page says it records; (3) every number in the result recomputed from the rows; (4) the claim kept inside the fixture (one emulator image, adb-reverse signalling, a peer on the runner); (5) the WebTransport re-dial advocate: is the `built` arm at its best, and does the emulator's switch change the path the peer sees at all; (6) nothing outside the brief changed (no product file); the line-doc size step on the merge with `claude/release-v0`.
Rules out: rerunning the emulator cell (a review recomputes, it does not remeasure, unless a check needs it); any change to the work.
Output: `docs/queue/DATA-CHANNEL-SWITCH-REVIEW/findings.md`; ends "ready to merge" or with fix rows appended.

## Resume

2026-12-23 06:03 UTC: 06:50 UTC: findings pushed (no blocker; M1, M2, m1, n1); next: ledger.py done
2026-12-23 06:02 UTC: 06:35 UTC: lab tests 66 pass; 4 of 5 mutants killed, M2 (bytes lost by failure time, not ask time; survives); merge onto release-v0 d38be878b clean, line docs within size, links as release-v0; next: gate --quick on the merge tree, advocate, findings.md
2026-12-23 06:00 UTC: 06:20 UTC: rows recomputed: kept 20/20, 0 bytes lost, offers, pair times hold; 'middle' of 10 is the 6th value (drop 1313 vs median 888, bimodal) -> M1; next: lab tests + mutants, line-doc size on merge, advocate, findings.md
2026-12-23 05:59 UTC: 06:08 UTC: checks 1-2 hold (page a6ba864bc before run 51254030398 at 05:12:48Z, only run of the workflow; rows equal the artifact but the two stated masks); next: recompute from rows in /tmp/dcs, advocate check, findings.md
2026-12-23 05:58 UTC: claimed. Next: the brief.

## Result

Done. No blocker; ready to merge: `claude/data-channel-switch`, `92de2c1c5` (PR 713). Findings: `docs/queue/DATA-CHANNEL-SWITCH-REVIEW/findings.md`.
Checked: the page (`a6ba864bc`) precedes run 51254030398 (05:12:48Z, the workflow's only run), later edits a rename and a link; the committed rows equal the run's artifact but the two masks the page names; kept 20 of 20, died 20 of 20, 0 bytes lost, 60 of 60 frames a round, offers, restarts and the order of events recomputed; quotes found; no product file changed; the workflow as §CI machines asks; lab tests pass, 4 of 5 mutants killed; the merge onto `claude/release-v0` `d38be878b` clean, line docs within size, links as the base.
Advocate for the re-dial: the `built` arm was at its best (one dial, no frame failed); its 13 to 74 ms waits rest on a 1.7 ms path (*theory*: on cellular a dial grows, the channel's resend timer does not shrink), so the phone cell should read both arms' waits, not only `kept`.
M1 (minor, to the minors' row): "middle of 10" is the sixth value; the channel's drop median is 888 ms, not 1 313, split five under 0.5 s and five at 1.3 to 3.3 s; the owner's "about a second longer" should say half the drops.
M2: the channel verdict counts lost bytes by a failure's time, not its ask's, against the page's definition (shown on a synthetic row; the mutant survives); no effect here (0 failures); the one-line fix and its test are owed before the phone cell is read with it.
m1: the gate not run in this container (no WASM build), and no CI run at the tip; n1 in the findings.
For the owner, in plain words: the run was done as promised and its counts are right; the data channel did survive every emulated switch. Two corrections: the "about a second longer" wait is really half the switches under half a second and half 1.3 to 3.3 seconds, and a counting rule must be fixed before the phone test uses it.
