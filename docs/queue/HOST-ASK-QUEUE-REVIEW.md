# HOST-ASK-QUEUE-REVIEW

state: done
started: 2026-12-09 13:26 UTC
heartbeat: 2026-12-09 13:28 UTC
by: nStZy8PD
outputs: claude/work-ledger: this file; raw rows in docs/queue/HOST-ASK-QUEUE-REVIEW/ (blind.py, written from the protocol without reading analyze.py or assign.py; aa-switch.jsonl, n-switch.jsonl, from lab-host/results jobs 20261209-1201-askq-aa and -askq-n; job-148280064029-rounds.txt, the round lines of the runner's job log fetched from the GitHub API, run 48297322899; rederived.txt at margins 0, 1000 and 3000 ms). Nothing run against the host, no branch of the row's touched, no PR, no fix row (no blocker).
## Resume
2026-12-09 13:26 UTC: claimed (HOST-ASK-QUEUE done at 995014744, 12:52; first due row of docs/queue-2026-12-09.md, the two earlier files having none).
2026-12-09 13:28 UTC: done. Next: nothing for this row; the minors below are for whoever next edits docs/transport/evidence/host-ask-queue.md (form L's run, once the egress helper is on the host).

## Inputs read

* The brief (docs/queue-2026-12-09.md), HOST-ASK-QUEUE's protocol, its three amendments and the pilot section (all dated before the
  counted rows), its Result; claude/host-ask-queue 995014744 (the evidence, docs/transport/design.md's line, docs/lines/transport.md T3);
  lab/net-client/jump.mjs at the run's commit 71ec116a8 (the afterFill and error paths).
* **Rows from their sources, not the row's copies**: the runner's job log from the GitHub API (job 148280064029, westus2,
  tcp_connect_ms 179.6-181.2); the host's switch logs and status from origin/lab-host/results (both jobs exit 0, not timed out,
  at 5ae01d87e, 12:02:39-12:07:09 and 12:07:24-12:36:55 UTC).

## Findings

**Reproduced (measured, re-derived blind).** blind.py (a check placed only whole and 1 000 ms clear of both ends of a slot;
per-block medians per arm and cell; paired (X-P)/P a block; median over blocks; 10 000 block resamples, seed 1) gives every
number of the evidence's table: 470 checks in the log, 243 placed (P 79, R 80, W 84), 33 in the A/A job; R-P J1 jump -34.9 %
[-43.8, -28.6], J3 -43.7 % [-45.7, -41.3]; W-P J1 -7.8 % [-22.6, -3.1], J3 -29.0 % [-32.5, -26.2]; every fill line; A/A J1
+15.0 % [-16.2, +46.1]; the all-check medians (J1 P 677, R 439, W 625 ms; J3 P 1 090, R 619, W 758.5). No placed check has an
error or afterFill; RcvbufErrors never rose. The one failed check (round 271, "Opening handshake failed") began 1 250 ms before
slot 20's end and ran across the switch: dropped, rightly. PR 473's fill reading (J1 x1.04 or more in 0 of 9 blocks, J3 in 3 of 9)
reproduced. **The verdict, a tie that keeps P, provisional, follows from the rule as written** (form L not run, and the rule asks
both forms), and no document moves a default or claims a wire change: design.md's line says "Decides: form L, then the owner".
**No blocker.**

* **m1: the N-form J1 condition hinges on one check at the slot margin.** At 1 000 ms, A/A block 1's PP slot keeps two J1
  checks (692, 1 585 ms; the third, 635 ms, starts 603 ms into the slot), so its median is 1 138.5 ms and PP-P +46.1 %. At margin
  0 the third is kept, the A/A J1 interval is [-16.2, -11.2] and R's -34.9 % passes on N; at 3 000 ms R's J1 is -40.4 % against
  +46.1 % (rederived.txt). The evidence names the 1 585 ms check; it should also say the 46.1 % is the median of two checks and
  that the J1 condition flips at margin 0, so "R fails J1 on N" reads as the A/A's thinness, not R's (the evidence's last line,
  an A/A of 6 blocks or more, is the right remedy). The verdict does not move: L is missing either way.
* **m2: W's J1 gain is margin-sensitive too**: -6.5 % [-22.6, +0.0] at margin 0 (the interval reaches 0), -20.6 % [-23.6, -3.1]
  at 3 000 ms. The "8 %" in design.md and the plain words is the 1 000 ms reading only.
* **m3: "no fill cost above +3 %" understates R's J3 fill**: +2.7 % [+0.9, +4.5], an interval excluding 0, above +4 % in 3 of 9
  blocks. By the rule it passes (the median is not above +3 %), but the owner's plain words ("neither made the full download slower
  by more than 3 %") should say a small fill cost, about +3 %, is measured for R after a near jump. And the A/A's own fill spread
  (J1 fill +5.8 % [+1.7, +9.9]) is wider than the +3 % threshold, so at two A/A blocks the fill clause cannot see a +3 % cost; W's
  "fills 5-6 % faster" lies inside that A/A spread and is a reading, not a gain.
* **n1: the order is not balanced as the evidence says.** "A Williams square and its mirror (every arm at every position equally
  often)" holds for 6 blocks; the job ran 9 (rows 0-5, then 0-2 again), so P sits first, second, last 3, 2, 4 times and R 3, 4, 2
  (n-switch.jsonl). A small order imbalance; no sign of a position effect in the per-block rows, but the sentence is not true of
  this job.
* **n2**: the one runner, one region (westus2), one series, 2 A/A blocks and N only are all stated in the evidence's fixtures; nothing
  to add.

## Result

1. **The measurement is sound and reproduced** (measured; fixtures: the lab host at release-v0 5ae01d87e, its path capped near
   53 Mbit/s each way outside both machines, form N only; one GitHub-hosted 4-vCPU runner in westus2, 180 ms TCP connect, software GL
   and decode; dbts_b1-q8-g8 only; 9 blocks of 60 s, A/A 2 blocks). Every number re-derived from the job log and the switch logs.
2. **The verdict stands**: a tie, P kept, provisional, for want of form L; no default or wire moved. No blocker, no fix row.
3. Minors for the next edit of the evidence: m1 (the J1 A/A spread is two checks and flips at margin 0), m2 (W's J1 margin-sensitive),
   m3 (R's J3 fill +2.7 % excludes 0; the A/A fill spread exceeds the 3 % threshold), n1 (9 blocks are not a balanced Williams design).

In plain words, for the owner: I re-did the arithmetic of this run from the raw logs, without looking at its analysis script, and got
the same numbers. Ranked streams really did bring a jumped-to frame up about a third to two fifths sooner in every round, and the
send window that follows the congestion window helped too, mostly on the short jump. The run calls it a tie only because the plan
written beforehand also needs the LTE-like link (not installable on the host yet), and its control run was too short: whether
ranked streams "beat the noise" on the long jump depends on a single slow check at the edge of a slot. Two small corrections for
the record: ranked streams do cost a little on the download after a short jump (about 3 %, measured, not zero), and the control
run's own noise on the download is larger than 3 %, so the "no cost above 3 %" test could not have caught a cost that small. None
of this changes what you are asked: the wire stays as it is until form L runs and you decide.
