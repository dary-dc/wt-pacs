state: started
started: 2027-01-01 02:47 UTC
heartbeat: 2027-01-01 03:33 UTC
by: wB58yqhw
outputs: (none yet)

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
