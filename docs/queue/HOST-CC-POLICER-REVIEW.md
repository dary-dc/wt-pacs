state: done
started: 2026-12-09 14:46 UTC
heartbeat: 2026-12-09 14:49 UTC
by: HyxBexhL
outputs: claude/work-ledger: this file; raw rows in docs/queue/HOST-CC-POLICER-REVIEW/ (blind.py, paths_blind.py, rate_blind.py, written here without reading analyze.py, assign.py, policer.py, paths.py or growth.py; n1-, n2-, p-job-rows.txt, the round lines of the runners' job logs fetched from the GitHub API; rederived.txt at margins 0, 1000 and 3000 ms; paths-blind.txt; rate-blind.txt); docs/queue-2026-12-09.md: HOST-CC-POLICER-FIX and HOST-CC-POLICER-FIX-REVIEW appended. Nothing run against the host, no branch of the row's touched, no PR.
## Resume
2026-12-09 14:46 UTC: claimed (docs/queue-2026-12-09.md: files 1 and 2 have no due row; HOST-CC-POLICER done 14:23 UTC, the first due row). Next: read docs/queue/HOST-CC-POLICER.md, its protocol and rule, the job logs and the switch log; re-derive the rows and the verdict blind; findings here.
2026-12-09 14:48 UTC: rows re-read from their sources (job logs 148311159486, 148335997568, 148362138053 via the GitHub API; lab-host/results trees identical to the row's copies); blind.py reproduces the table; findings next.
2026-12-09 14:49 UTC: done, one blocker (B1), two minors, a nit. Next: HOST-CC-POLICER-FIX, then HOST-CC-POLICER-FIX-REVIEW (a session that wrote none of the three).

## Inputs read

* The brief (`docs/queue-2026-12-09.md`), the program's rank 3 (`docs/queue/TRANSPORT-HOST-PROGRAM.md`), HOST-CC-POLICER's
  protocol and its amendment (written 10:22 and 11:09 UTC, before any row: N1's job started 12:53), its Runs and Result,
  `claude/host-cc-policer` 6d527b85c (`docs/transport/evidence/controller-real-path.md`, `docs/lines/transport.md` T1,
  `docs/transport/design.md` §Open).
* **Rows from their sources, not the row's copies**: the runners' job logs from the GitHub API (runs 48306211190, 48313326718,
  48320711679; jobs 148311159486, 148335997568, 148362138053); the host's answers on `lab-host/results` (jobs
  `20261209-1252-ccp-n1`, `-1331-ccp-n2`, `-1410-ccp-p`), whose trees are the row's `*-host/` copies exactly (cc2ceb0d1,
  5097840be, f85028227). Each job: exit 0 at commit 5ae01d87e, 36, 36 and 9 slots of 45 s.

## Findings

**Reproduced (measured, re-derived blind).** `blind.py`, written from the protocol alone (a check placed only whole inside a
slot, 1 000 ms clear of both ends; per-block medians; paired fractions of A; median over complete blocks; 10 000 block
resamples, seed 1), gives every number of the evidence's table exactly: fill B-A **-6.9 % [-8.3, -5.5]** (N1, 12 blocks),
**-7.5 % [-8.5, -6.5]** (N2, 11), -10.5 % [-12.1, -8.5] (P, 3); AA-A -0.3 % [-2.1, +0.7], +0.0 % [-0.4, +1.2], -2.4 % [-4.1,
+1.5]; placed 268 (85, 90, 93), 235 (74, 82, 79), 56 (17, 18, 21); first shown -8.5 %, -8.6 %. **No check failed inside a
slot** (the 4 and 10 failures, and both runs' red conclusion, fall between slots); no placed check saw `RcvbufErrors` rise.
**The verdict holds at margins 0 and 3 000 ms** (fill B-A -6.7 to -7.7 %, every interval excluding 0 and outside the A/A
spread). The flag took effect (P's rows: B's cwnd 655 707 B at its first row against about 250 000 for A). **By the rule as
written, BBR gains in both runs.** The P path counts reproduce too (fills: 103 834, 129 660, 140 697 packets; 1 lost, in A;
one congestion event, in A; B 1.29 MB sent by the first row, A and AA 0.49-0.50).

* **B1 (blocker): the mechanism the result gives the owner is contradicted by the row's own path rows.** The evidence's Verdict
  ("these fills never reached the path's cap. A 7.52 MB fill averages about 15-17 Mbit/s ... with no loss and no queue (RTT
  flat). So the policer was never met"), its Never-claims ("rates above about 50 Mbit/s"), the Result's second bullet, T1's
  line ("the cap never met"), `design.md`'s ("loss-free below its cap") and the plain words ("the transfer never got near the
  path's speed limit") all rest on the average over the client's fill time, which includes the page, the handshake at 156-198
  ms and the decode. On the server, every fill sends nearly all of its 7.52 MB between its first and second rows: **median
  56.0 Mbit/s for A and AA, 49.7 for B** (*derived* from P's 1 s rows, `rate-blind.txt`; a lower bound, the bytes may leave in
  less than the second), at or above the ~53 Mbit/s cap (HOST-CEILING). So each fill does meet the cap, for about one second;
  what the 1 s rows cannot show is what happened there. "No queue (RTT flat)" is not supported: the rows sample before and
  after the burst, and the peak RTT over min RTT is 1.00-1.01 only as a median (max A 1.24, B 1.17, AA 1.11, `paths-blind.txt`;
  one A fill above the protocol's 20 %). The verdict stands; the explanation and the scope must change: B's start sends more in
  the first second, then both run at about the cap (Cubic's sends above it with one loss in 20 fills: a buffer absorbs it, or
  the cap is not a tight policer, *derived*, not resolved); the policer reading is not obtained **because the 1 s rows cannot
  resolve a 1 s burst**, not because the cap was never met; the later row's need is finer path rows or a fill that stays at the
  cap for several seconds.
* **m1**: "peak RTT over min RTT 1.00-1.01" is the per-arm median; state it so, with the maxima (folded into B1's fix).
* **m2**: "73 fills, each 7.52 MB" counts two AA sessions cut at their slot's end (slot 1 session 15, 4.01 MB; slot 6 session
  15, 4.29 MB): 71 whole fills; the totals of packets include their partial sends. Say so or count them out.
* **n1**: the evidence says the protocol was amended at 11:12 UTC; the status file's stamp is 11:09.

No other finding: the rule was applied as written, the prediction stated before the rows, the default not moved, the host's
ceiling and the runners' limits named.

## Result

* HOST-CC-POLICER's numbers and its verdict reproduce exactly from the job logs and the host's results (*measured*, re-derived).
* One blocker: the explanation "the fills never met the cap" is wrong by its own server rows (each fill sends at about the cap
  for one second); the fix rewrites the explanation and the scope, not the verdict.
* Fixtures and limits: the three runs as the row ran them (lab host cap about 53 Mbit/s each way; GitHub-hosted runners in
  westcentralus, us-west-2, westus2; `dbts_b1-q8-g8`; one session; server path rows at 1 s, P only, 3 blocks).

**For the owner, in plain words**: the earlier run found that BBR, the other way the server can pace its sending, loaded the
DBT volume about 7 % faster than the default. I re-read every raw number from the test machines' logs and the lab host's
records and got the same answer, so that result holds. But the explanation it gave you was wrong in one place: it said the
transfer never came close to the link's speed limit. In fact, once the connection has started, the server pushes almost the
whole volume in about one second at roughly the limit; the "slow" average came from counting the page start and the decoding
too. BBR wins because it starts faster in the first second. What happens exactly at the limit is too quick for our once-a-second
server records to see, so that question stays open. A fix row corrects the text; nothing for you to decide.
