state: done
started: 2027-01-01 04:56 UTC
heartbeat: 2027-01-01 06:39 UTC
by: vmgEkMwU
outputs: claude/work-ledger 67f0bdf395 docs/queue/RESTART-AFTER-IDLE-FIX-2-REVIEW/; no PR; PR 1113 not merged

## Plan

Decided: whether FIX-2's verdict (no restart held one round passes; none adopted; PR 1113 not to merge) holds.
1. Recount v4-one-round and v5-clean-peak (overflow in the 400 ms after the restart, packets in those 400 ms, first
   drop, stop time) from the raw relay logs with a reader written here, not the branch's nor the last review's `read.py`;
   a count that differs from the Result is a finding.
2. Time the branch's code (795ae3e815, option 2) against the parent 65bd28db8d, interleaved, fresh seeds (rounds 44+),
   r40 FLICK 0/3 %, D and DS, by the branch's `run.sh`: as many rounds as fit ~45 min (aim 6). Refutes "held one round
   overflows as the parent" if fix overflow is well under the parent's.
3. Mutants redone on `loss_bound`, the 11 named plus one of mine; CI's run on 795ae3e815 read; diff scope read.
Ends "holds" (verdict stands) or blocked for the owner (what the owner must decide).

## Resume

2027-01-01 06:36 UTC: Rerun done and pushed: r40 12 rounds overflow 400 ms fix 26/48, parent 20/48, slow 0/48; both readers agree. Next mutants in a worktree of 795ae3e815
2027-01-01 06:28 UTC: Rerun at round 54 of 55; next recount at end, mutants
2027-01-01 06:10 UTC: Rerun at round 51 of 55; interim r40 8 rounds: overflow in 400 ms fix 15/32, parent 12/32. Next recount at end, mutants
2027-01-01 06:00 UTC: Rerun at round 49 of 55 (~6.5 min a round, ends ~06:40), rows pushed; next recount, mutants
2027-01-01 05:42 UTC: Rerun at round 48 of 55, rows pushed; next wait (~06:05), recount with count.py, mutants
2027-01-01 05:32 UTC: Rerun past round 45 (c725 rounds done at 46), rows pushed; next wait, recount, mutants
2027-01-01 05:13 UTC: Rerun round 44 of 44-55 done, rows pushed to the review's rows/; run continues in /home/user/rows (run.sh K0=44 K1=55 C725_ROUNDS=3); CI read green (run 53089259210). Next: wait, recount with count.py, mutants
2027-01-01 05:02 UTC: Recount pushed (count.py, recount.out: every FIX-2 count matches). Rerun rounds 44-55 r40 + 3 c725 running: PAR=/home/user/m-par FIX=/home/user/m-fix FX=/home/user/fx ROWS=/home/user/rows K0=44 K1=55 C725_ROUNDS=3 bash run.sh; next mutants, CI
2027-01-01 04:57 UTC: Plan pushed; trees /home/user/m-par (65bd28db8d) and m-fix (+795ae3e815 loss_bound.rs) building; next fixtures, then run.sh K0=44 K1=55 C725_ROUNDS=0
2027-01-01 04:56 UTC: claimed. Next: the brief.

## Result

Done 2027-01-01: **holds**, no blocker. FIX-2's verdict stands: no restart held one round passes; PR 1113 (`claude/restart-after-idle` at 795ae3e815) not ready, not to merge. `docs/queue/RESTART-AFTER-IDLE-FIX-2-REVIEW/findings.md`.
Recount (**measured** rows, read by this review's own `count.py`: longest silence a flight follows): every count of v4-one-round and v5-clean-peak matches the Result and §6.
Rerun of cap (2), the branch's code (**measured**, branch's `run.sh`, rounds 44-55 fresh seeds, interleaved against 65bd28db8d, 120 visits, none errored): r40 FLICK overflow in the 400 ms after the restart 26/48 fix against 20/48 parent; none slow (0/48 under 535 datagrams); late 16/48 against 14/48; c725 3 rounds stop p50 within 4 ms, no overflow. Both readers agree. The screen's 2/8 against 4/8 does not replicate (m1).
Mutants: the branch's 11 each fail a test; 6 of mine survive (m3, moot while unmerged). CI green on 795ae3e815 (run 53089259210). Scope: nothing outside the brief. m2 (a wording), m4 (read, no action).
Fixtures: one relay in a 4-core container, r40 (20 Mbit/s, 20 ms, 170 pkts), c725 (103 Mbit/s, 13 ms), dbts_b1 sizes padded, bbr-bound --initial-window-bytes 240000 --shallow-send-buffer, Chromium headless; 12 visits a cell on r40, 3 on c725.
For the owner, in plain words: I checked the second attempt again on fresh runs. The version left on the branch does not stop the buffer overflowing after a pause (26 of 48 visits against 20 of 48 without it) and does not make the picture arrive sooner. Its earlier, smaller test only looked better by chance. The verdict stands: nothing to merge. Your decision: close PR 1113 unadopted (my recommendation), or ask for a different kind of limit that lasts beyond the first round trip after a pause.
