state: done
started: 2026-12-24 23:27 UTC
heartbeat: 2026-12-24 23:33 UTC
by: d1k9Ftfq
outputs: review of claude/native-keep-alive-arm 311508523 (PR 834); findings ledger 5db770309

## Plan

Decided: a blind review of `claude/native-keep-alive-arm` at 311508523 (PR 834) against NATIVE-KEEP-ALIVE-ARM-FIX's brief; nothing merged (the row says not merged).
1. The cell is §1.6's as written: `quic-part-levers.md` §1.6 read against `docs/native/evidence/client-keep-alive.md` and `keep_alive_cell.sh` (arms, fill, the change, rounds, seeded order).
2. Page before rows: the page's commit is an ancestor of the rows' commit, and the page's table unchanged after the run.
3. Rows recomputed: the done counts per arm from `lab/switch-client/rows/2026-12-24-keep-alive/`; the outcome row of the page's table applied to them.
4. N's arm follows: B3 and §Sitting 3 against that outcome; `phone.py`/`phone_test.py` changes, if any, read.
5. M1's corrected §5.3 against quinn-proto 0.11.19 source; m1–m3 read; tests rerun and one mutant redone where the container allows; nothing outside the brief changed.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-24 23:31 UTC: read 311508523; page before rows, runs.tsv recomputed; candidate M1 (cause contradicted by lost-0 rows). Running tests (switch-client, phone_test.py), then findings
2026-12-24 23:30 UTC: read 311508523: page fdb7bcf47 pushed 22:35:02 before rows (8c1c8bae2), pre-registered part unchanged; runs.tsv recomputed identical; B3/Sitting 3 arithmetic checked. Candidate M1: the page's cause (route back late in netem) contradicted by migration-arms-emulated lost-0 (route at once, C0 died 38/40). Next: tests rerun (cargo test -p switch-client, phone_test.py), line-doc size, findings
2026-12-24 23:27 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/native-keep-alive-arm` at `311508523` (PR 834): no blocker; not merged, as the row says. Findings: `docs/queue/NATIVE-KEEP-ALIVE-ARM-FIX-REVIEW/findings.md` (ledger `5db770309`).
Checked: the page (`fdb7bcf47`) was pushed at 22:35:02Z, before the rows' push at 22:44:44Z, and its pre-registered part is unchanged. The seeded order and `runs.tsv` were recomputed and are identical. The table holds: C0 ended done 16/20, C0-ka 20/20, E-err 20/20. The verdict is the page's third row. The B3 and Sitting 3 figures were recomputed (6.6, 9.7 and 10.2 GB; 470–510 min). 31 switch-client tests pass, the `phone_test.py` mutant fails as it should, the line doc is 12 261 B and the comment budget is ok.
Attacked first: the cell follows §1.6 exactly, but §1.6 names `emulate.sh` while its own evidence of C0 dying (78/80) comes from `emulated.py` with netem. N's arm (`--arms D1,E-os`) follows from the rows as pre-registered.
M1 (major, not blocking): the page's theory says C0 lived because the route came back sooner than in the netem emulation. That emulation's `lost-0` rows contradict it: the route came back at once there too, and C0 died in 38 of 40. Action today: NATIVE-KEEP-ALIVE-LATE-ROUTE's brief is amended in place. It must correct that sentence first, then choose between its knob and the simpler form (§1.6's arms on `emulated.py` `lost-0` on a netem runner). m1 and m2 are wording only.
ready to merge: claude/native-keep-alive-arm, 311508523.
For the owner, in plain words: the keep-alive test was run fairly and its decision to drop the keep-alive arm from the phone sitting stands. But the reason it gives for why the "do nothing" client mostly survived is wrong: the earlier test, where that client nearly always died, had the network come back just as fast. So the follow-up test should reuse that earlier setup, not add a new delay knob based on a wrong reason.
