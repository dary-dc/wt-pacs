state: done
started: 2026-12-12 15:25 UTC
heartbeat: 2026-12-12 15:29 UTC
by: QcjqQWUq
outputs: docs/queue/BBR-START-REVIEW/ (rederive.py, mutants.txt); findings below; no blocker, so no fix row; no code, no PR
## Resume
2026-12-12 15:29 UTC: done. Nothing to resume.
## Result

Reviewed blind `claude/bbr-start` 6ccd334cd and `docs/queue/BBR-START.md` (81850a73e). **No blocker.** Two minors, three nits.

1. **The rules came before the rows (checked).** Step 1's rule 13:52:26 (87077acfe), its burst amendment 14:00:01, first row
   `t` 14:00:07; step 2's rule 14:29:58 (e03690bda), its CLEAN correction 14:30:07, first row 14:30:19 (the rows' own
   timestamps). The 15-round extension (cfc0d127b, 14:06:32) came 3 s after rounds 0-4 were pushed; it is disclosed as decided
   on the void count, and the 5-round reading gives the same word, so it moves nothing. `verdict.py`'s step-1 code did not
   change after step 1's rows (385d5d7d5 adds CLEAN to LINK and step 2 only). Voids are even across arms (20/20/19 of 60;
   15/16/14 of 128).
2. **The intervention, from its own pair of arms (re-derived, `rederive.py`, own bootstrap).** AR costs against AB on 4 of
   the 6 start readings (the run reproduced the cost); AH/AR helps on LOSS J1, LOSS X, DEEP18 X first pictures (0.936, 0.939,
   0.930) and both exact frames (0.878, 0.915), DEEP18 J1 a tie (0.950), costs on none; AH/AB ties all six. **Holds**, as written.
3. **Step 2 re-derived:** AR costs on 10 start readings, AS/AR helps on 9 (DEEP18 J1 first picture the tie), AS/AB costs only on
   DEEP18 J1 and J3 jumps (1.216, 1.096). Blown (lost_bytes > 1 MB) LOSS AB 19, AR 0, AS 26 of 32; JIT 31, 5, 30; in flight in the
   first 500 ms LOSS 344 / 205 / 534 kB; one-sided Fisher AS > AB on LOSS p = 0.0497. **Recovers; not the start to carry**, as written.
4. **The start against its source:** all six quoted pieces of draft-ietf-ccwg-bbr-06 found verbatim (fetched 2026-12-12, whitespace
   collapsed). The patch floors the estimate at C.InitialCwnd / min RTT (quinn's 240 000 B) for 10 rounds; the named departures hold.
5. **m1, an unnamed departure.** The floor sits in `target_bandwidth`, read by every `get_target_cwnd` (quinn-proto `bbr/mod.rs`
   after the patch, lines 172, 182, 194, 208, 289, 323): for its ten rounds it also holds Drain open until in flight is at most
   240 000 B and moves ProbeBW's gain-cycle checks and ProbeRTT's window, where the draft's nominal_bandwidth sets only the
   initial pacing rate. Not in `bbr-cost.md` §10's departures nor in its *derived* flood explanation. The verdict (not carried)
   stands; the next candidate's theory should name it.
6. **m2, a test gap.** The floor's `max` with the estimate is untested: mutant C1 (the start replaces the estimate) passes all 14
   crate tests. The code reads correctly. Also verdict_test leaves the "at least half" boundary (R4) and AH's rounds value (R8)
   unpinned; neither changes a verdict here (`mutants.txt`). BBR-START's own 24 mutants are listed without their diffs.
7. **Nits.** n1: §10 says AS helps on "JIT's every first picture, fill and jump"; J1's jump is a tie (0.896 [0.410-1.061]), the
   count of 16 is right. n2: Result item 1 omits AH's 3/30 blown on LOSS (in §10). n3: p = 0.0497 is at the 0.05 line; say so.
8. **Fixtures and limits** (the reviewed run's): `dbts_b1-q8-g8` with `dbts_b1`, one DBT volume; the userspace relay on one
   4-vCPU container, 104 of 564 visits voided by its timing guard; headless Chromium, software decode, the `telemetry` build; no
   host, phone or real link. This review ran nothing against any host; it read the pushed rows and the patched crate.
9. Owner decision: none.

**For the owner, in plain words**: I checked BBR-START's work from scratch. The test plans were written down before any
measurement, the numbers come out the same when I recompute them with my own script, and the quote from the BBR authors'
draft is exact. So the two conclusions stand: the corrected speed reading's 0.1 s start cost comes from the release's
over-sized first burst, and the draft-style start buys the 0.1 s back but floods the lossy test links again, so it is not
the one to carry. One thing the write-up misses: the start's floor also changes when BBR stops draining its queue after
start-up, not only the window size, and that is likely part of why it floods; the next attempt should account for it.
One check in its code (that the floor never lowers a higher measured rate) has no test; the code is right today.
