state: done
started: 2027-01-01 02:47 UTC
heartbeat: 2027-01-01 03:53 UTC
by: wB58yqhw
outputs: claude/work-ledger d03e3ec8b0 docs/queue/RESTART-AFTER-IDLE-FIX-REVIEW/; no PR; fix rows RESTART-AFTER-IDLE-FIX-2 and its review

## Plan

Decided: whether PR 1113's claims hold: the overflow after the idle on the parent and gone on the fix, the stop no earlier, timed interleaved (§Reviews, blind: this session wrote none of it).
1. Recompute §4 from `rows/v3` (rows and raw relay logs) with a reader of my own, not `read.py`'s output.
2. Redo the mutants of the five tests on `loss_bound.rs`; look for the simpler form and anything outside the brief.
3. Rerun: the two trees (list-a-stream-each 65bd28db8d, and it with the fix's final `loss_bound.rs`), the rig of `lab/restart-after-idle/run.sh`, r40 FLICK 0/3 % D and DS, interleaved, fresh rounds (K 12 up), as many as about 90 minutes give; read overflow in 400 ms, drops, stop.
4. `cargo test`, gate on the branch; findings in `docs/queue/RESTART-AFTER-IDLE-FIX-REVIEW/findings.md`.
Ends "holds" (the fix's verdict, not adopted, stands) or fix rows. Not merged.

## Resume

2027-01-01 03:33 UTC: 03:33: rerun round 17 of 19 done; rows to round 15 on the ledger. Next: RUN DONE (~03:47), rows pushed, mutants (scratchpad mut.sh on the checked-out branch), findings, fix rows.
2027-01-01 03:10 UTC: 03:11: rerun rounds 12–13 done (rows on the ledger at e63a54c907 for round 12); first finding: fix round 12 D 3 % overflowed 119 ms after the restart (284 packets in 100 ms: BBR's window as the floor, no pacing). Mutants owed after the run. CI on PR 1113: gate (product) red on check_personal_paths (run.sh's /home/user paths). Next: wait for RUN DONE (~03:50), read, findings.
2027-01-01 02:52 UTC: 02:53: §4 recomputed from rows/v3 by an independent reader: every count matches. Rerun started 02:52: the branch's run.sh unchanged, K0=12 K1=19 (r40 FLICK 0/3 %, D, DS, both trees interleaved, fresh seeds, 64 visits, ~60 min), m-fix = 65bd28db8d + f506af5c27's loss_bound.rs (8f74b9b51e, local), rows /home/user/m-rows. Next: wait for RUN DONE, then mutants (scratchpad mut.sh), read, findings.
2027-01-01 02:49 UTC: 02:58: plan pushed; trees /home/user/m-par (65bd28db8d) and /home/user/m-fix (+ the branch's loss_bound.rs, 8f74b9b51e local) building via /home/user/m-log/build.sh. Next: recompute §4 from rows/v3, mutants, then the rerun (run.sh, K0=12).
2027-01-01 02:47 UTC: claimed. Next: the brief.

## Result

Blind review of PR 1113 (claude/restart-after-idle f506af5c27). Findings: docs/queue/RESTART-AFTER-IDLE-FIX-REVIEW/findings.md.
§4 recomputed from rows/v3 by an independent reader (read.py). Every count matches.
Rerun (measured, 8 fresh rounds): r40 FLICK 0/3 %, D and DS, interleaved against list-a-stream-each 65bd28db8d, 64 visits, one relay in a cloud container. Rows and raw logs are beside the findings.
Overflow in the 400 ms after the restart: 15/32 on the parent against 2/32 on the fix. Stops over 1590 ms: 13/32 against 8/32. 3 fix stops were over 2 s (slow restarts, ~364 packets in 400 ms).
Pooled with the fix row's run: overflow 36/80 against 2/80, late 27/80 against 23/80. Neither run separates the trees on late stops.
B1: "the overflow is gone (0/48)" does not replicate. Two D 3 % fix visits overflowed from 119 and 174 ms, with bursts over the line rate (BBR's window as the floor, derived). §4, §5 and the owner paragraph need correcting in place.
B2: CI's gate (product) is red on PR 1113. check_personal_paths flags run.sh's /home/user paths.
m1: after a restart the cap regrows one packet a round until a lossy round, so it lasts the whole session (read). This is the cause of the slow restarts.
m2: the 8 named mutants fail a test. 3 new ones survive: the older cap replaced, the idle timed from the last empty batch, and the BDP floor dropped (the floor is likely removable).
m3: the fix was timed on the list's tree, not the PR's, and today's asks were not measured with it.
The verdict holds: not ready, not merged. c725 was not rerun.
Appended RESTART-AFTER-IDLE-FIX-2 (B1, B2, then a restart cap held one round) and its review.
Owner: nothing to decide.
