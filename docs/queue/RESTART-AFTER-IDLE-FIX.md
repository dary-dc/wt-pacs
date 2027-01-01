state: done
started: 2026-12-31 23:25 UTC
heartbeat: 2027-01-01 02:45 UTC
by: 4q9SNsK7
outputs: claude/restart-after-idle f506af5c27, draft PR 1113 into claude/release-v0

## Resume

2027-01-01 02:39 UTC: 02:39: run done, rows and read at 8a25cdf123. Fix: no overflow in 400 ms (0/48 vs 21/48) but late stops 15/48 vs 14/48: 8 slow restarts (~350 packets/400 ms, ~2.05 s). Next: evidence §4–5, design.md line, line doc, gate, draft PR.
2027-01-01 02:20 UTC: 02:20: third cap's run in round 9 of 12. Next: RUN DONE, §4, verdict.
2027-01-01 02:01 UTC: 02:01: third cap's run in round 6 of 12 (r40 only from here, ~7 min a round); rows pushed. Next: RUN DONE, §4, verdict.
2027-01-01 01:41 UTC: 01:41: third cap's run in round 4; so far no overflow in 400 ms on the fix (0/20 against 8/19), but 3 of 20 fix visits restart at ~360 packets a 400 ms and stop ~2.05 s. Next: wait for RUN DONE (~03:30), then §4 and the verdict.
2027-01-01 01:21 UTC: 01:21: third cap's run in round 2 (rows pushed to lab/restart-after-idle/rows/v3). Next: wait for RUN DONE (~03:30).
2027-01-01 01:02 UTC: 01:02: third cap's run in round 1 ; so far no fix visit overflowed. Next: wait for RUN DONE in /home/user/m-rows/run.log (~02:50), copy rows to lab/restart-after-idle/rows/v3, evidence §4, gate, PR.
2027-01-01 00:47 UTC: 00:47: second cap (rows/v2) held D 0 % to ~15 kB flights (rates app-limited), stop 2 s; third cap (at least BBR's window at the restart) at 19306b377d, tests mutated; its full run started (m-fix at the three commits, rows /home/user/m-rows). Next: read after round 0.
2027-01-01 00:21 UTC: 00:21: first cap (regrown 1,2,4…) still overflowed 430–610 ms after the restart (rows/v1, 2 rounds), stopped; second cap (a packet a clean round until a lossy round) at 9202459b1e, tests mutated; its run started (nohup /tmp/claude-0/m/run.sh, rows /home/user/m-rows, m-fix at 8ff615ad57). Next: read after round 0; results into evidence §4.
2027-01-01 00:04 UTC: 00:04: run going (1 r40 FLICK D: first 1916 steps 1512 dia); rows copied to lab/restart-after-idle/rows at 293b8f0da0; evidence §1–3 written. Next: wait, then §4 results, design.md line, gate, draft PR into claude/release-v0.
2026-12-31 23:53 UTC: 23:58: the run is going (nohup /tmp/claude-0/m/run.sh, rows /home/user/m-rows, 12 rounds r40 FLICK 3/0 % D DS + 6 rounds c725 FLICK JUMPS 3 %, both trees interleaved; ~2 h). Committed 9282da9b3b: lab/restart-after-idle/run.sh, read.py. Next: rows to lab/restart-after-idle/rows as they land, then docs/transport/evidence/restart-after-idle.md. A fresh session must rebuild the trees (see the run.sh header) and restart from the round after the last in rows.
2026-12-31 23:43 UTC: 00:05: option 1 read (quinn's BBR has no restart from idle; its pacer sends 1.25 windows/srtt, BBR's pacing rate only a metric); option 2 committed on claude/restart-after-idle 8ff7df0036 (loss_bound.rs, 3 tests, 5 mutants fail). Next: trees /home/user/m-par (list-a-stream-each 65bd28db8d) and /home/user/m-fix (+fix) building, then the interleaved run (script in the evidence file's §Rig).
2026-12-31 23:28 UTC: 23:45: reading quinn's BBR and pacer (target/release/build/quinn-proto/*/out); branch claude/restart-after-idle from release-v0 8f4e57e668 created locally, nothing pushed. Next: the fix in loss_bound.rs, then the rig from LIST-STREAM-EACH-SLOWER-CAUSE/page.md §1.
2026-12-31 23:25 UTC: claimed. Next: the brief.

## Result

Option 1 read: quinn's BBR has no restart from idle, and its pacer sends 1.25 windows per smoothed RTT. It never reads BBR's pacing rate (read).
Option 2 built in loss_bound.rs (claude/restart-after-idle f506af5c27, draft PR 1113 into claude/release-v0). After an idle longer than an srtt, the window is capped at the best rate × srtt / 1.25, at least one BDP and at least BBR's window at the restart. The cap then grows by one packet per clean round until a lossy round. 5 tests, 8 breakages caught.
Two earlier caps were stopped after 2 rounds. The first grew 1, 2, 4… packets a round and refilled the queue 431–609 ms after the restart. The second had no BBR-window floor and started with ~15 kB flights, stop 2 s. Rows in lab/restart-after-idle/rows/v1 and v2.
Measured, 144 visits, interleaved against list-a-stream-each 65bd28db8d, one relay in a container:
r40 FLICK 0/3 %, D and DS, 12 rounds: overflow in the 400 ms after the restart 0/48 with the fix against 21/48; stops over 1590 ms 15/48 against 14/48.
8 fix visits restart too slow (332–377 packets in 400 ms, stop 2024–2088 ms). 3 DS 0 % fix visits still overflowed 413–513 ms after the restart.
c725 FLICK and JUMPS at 3 %, 6 rounds: unchanged (stop p50 414–422 ms on both trees).
Verdict: the check fails. The overflow is gone but the stop is no earlier, so the PR is marked not ready. Next (theory): a restart estimate that is not app-limited, or RFC 7661 (option 3).
Gate: --quick stops at check_links. Its 3 unresolved links fail on release-v0's tip too. cargo test -p series-server is green. CI's run on PR 1113 is owed.
Evidence: docs/transport/evidence/restart-after-idle.md on the branch. The transport design's bbr-bound item and line doc were updated.
Owner: nothing to decide. The review row reads the PR; a better starting estimate would be a new row.
