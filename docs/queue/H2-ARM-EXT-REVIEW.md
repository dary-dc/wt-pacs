state: done
started: 2026-12-12 02:01 UTC
heartbeat: 2026-12-12 02:07 UTC
by: 6Rr6cjZ3
outputs: this file; docs/queue/H2-ARM-EXT-REVIEW/ on claude/work-ledger (rederive.py, rederived.txt, rederived-void90.txt, setup_checks.py, setup-checks.txt); claude/h2-arm-build 1a0028d43 (docs/lines/transport.md, one line); fix rows H2-ARM-EXT-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md. Reviewed: claude/h2-arm-build 12c6a0093 (rows and reads under lab/net-client/rows/h2-2026-12-11/ c1, c2, d1, d2, e2; evidence/h3-fetch.md §The extension; 9ce84d690), docs/queue/H2-ARM-EXT.md, lab-host/results 20261211-2212-h2x-c1, -2258-h2x-c2, -2345-h2x-d1, 20261212-0037-h2x-d2, -0130-h2x-e2, net-check runs 48886941870, 48894063076, 48900657764, 48907334243, 48913451239. Nothing changed on the reviewed code, nothing run against the host, nothing merged, no PR (none named).
## Resume
2026-12-12 02:07 UTC: **done.** Nothing to resume. Next: H2-ARM-EXT-FIX, then its review.
2026-12-12 02:05 UTC: own reader (rederive.py) equals h2_read on every held verdict once the warm-up round is dropped; setup checks reproduce (setup-checks.txt); found: W's K2 under policer-10 past §8.1.1's 90 s void limit (D1 5 of 5 cubic, D2 1 of 5), unapplied by h3.mjs (120 s) and h2_read. Next: findings, fix rows.
2026-12-12 02:02 UTC: the h3 rows of c1, c2, d1, d2, e2 equal their five workflow logs (428, 423, 128, 144, 412 lines, diff empty); every job file and out.txt byte-equal to lab-host/results; all five jobs, the deploy and the deploy back exit 0. Next: my own reader from §8.1/§8.1.1 (before opening h2_read.py), then setup checks from the job files.
2026-12-12 02:01 UTC: claimed. Next: re-read H2-ARM-EXT's rows against the net-check workflow logs and lab-host/results job files, setup checks, verdicts re-derived by §8.1.1's rule with my own reader before opening h2_read.py.
## Result
**Done, one blocker open** (fix rows appended). Findings below.
1. Rows, job files, setup checks and every held verdict of §The extension reproduce (my reader equals `h2_read`'s numbers once the warm-up round is dropped).
2. **B1**: §8.1.1's 90 s void is applied by neither harness nor reader; W's K2 under `policer-10` passes it (D1 every counted cubic round, D2 1 of 5), so K2 last W ÷ S and W ÷ H have no verdict.
3. **M1**: W's K1 under `bbr` lost 3 of 12 checks to a 15 s no-byte timeout: no verdict by §8.1's void share; the survivors' medians are censored low.
4. m1: SC5 not readable in these jobs; m2: the policer's n 4-6 against 8 pre-registered, and two D1 verdicts 0.007-0.010 inside their floors.
5. For the coordinator: `9ce84d690` (no K3 on an unread poll) is not on `claude/net-check`, which BBR-HOST-THREE and TCP-IDLE-ADOPT drive next.
6. Fixtures and limits: `usb_cine` (64 frames, lossy-sourced: a function check), `usb_cine-q8-g8` (467 kB MP4), `dbts_b1` served but no K3 in these profiles; one lab host of about 53 Mbit/s and two CPUs, the profile the bound; runners AWS us-west-2, Azure centralus, AWS us-east-1 (4 vCPU, headless Chromium 141, software decode); netem and a tbf policer, not a radio or a carrier's policer; 4-8 rounds a kind under the policer. The review ran nothing against the host; the whole gate not run (no code changed).
7. Owner: nothing to decide.

*For the owner, in plain words*: I checked last night's extra transport race from its raw records, with my own calculation, and the
numbers are right. One rule was broken: the plan says any single test that takes longer than 90 seconds does not count, and nothing
applied that rule. Under the simulated carrier rate limit, our WebTransport with the old congestion method took 104 to 110 seconds to
fetch sixteen ultrasound frames in every round of the first run, so those rounds should not count, and the claim "four to twenty-five
times slower than the others" on that test is not allowed by the plan. It was still clearly slower (the others took 4 and 23 seconds),
so the picture does not change, only how strongly it may be stated. Second, with BBR, the method the release uses, three of twelve
single-file tests stopped because no data arrived for 15 seconds, and they were left out, which makes BBR look better than it was:
the kept ones took between 2 and 67 seconds. A follow-up row corrects the write-up and makes the reading program apply both rules.

## Findings

**One blocker (B1), one major (M1), two minors (m1, m2), one note for the coordinator.** The rows, the job files, every setup
check and every verdict the evidence lists reproduce, except where B1 and M1 say the rule removes them.

**How it was checked (blind).**
1. *The rows against the workflow logs*: the `h3 {...}` lines of net-check runs 48886941870 (C1), 48894063076 (C2), 48900657764 (D1),
   48907334243 (D2), 48913451239 (E2), fetched with `gh api .../actions/runs/<id>/logs`, equal `c1.txt` ... `e2.txt` at
   `claude/h2-arm-build` `12c6a0093`: 428, 423, 128, 144, 412 lines, `diff` empty.
2. *The job files*: every file under `rows/h2-2026-12-11/job-C1` ... `job-E2` and each `out.txt` byte-equal to `lab-host/results`;
   status.json exit 0 for the five jobs, the deploy (`54d92c0b6`) and the deploy back (`621caeaa5`).
3. *My own reader* (`rederive.py` here), written from §8.1 and §8.1.1 before I opened `h2_read.py`: a check in a block when t0 and t1
   both fall inside the switch log's block; the round that straddles the warm-up dropped whole ("one warm-up round (discarded)");
   R per round; the median of R − 1 and a percentile bootstrap (10 000, numpy seed 1); m = max(2 %, K1 H′ ÷ H's interval); each
   bbr ÷ cubic floored by S's own bbr ÷ cubic (H2-ARM-RUN-FIX's correction). `rederived.txt`: every held verdict in §The extension
   reproduces (both `burst1-40` runs: K0 H worse, K1 W bbr ÷ cubic better, K2 stall H bbr ÷ cubic better; both `policer-10` runs:
   K0 H worse, K1, K2 last and stall H better, K2 last and stall H bbr ÷ cubic better, W ÷ S and W ÷ H worse on K1 and K2 last), and the
   medians table equal to the ms. My first pass kept D1's round 0 (its K0 and K1-S ran in the warm-up, its K2 in block 0)
   and moved both D1 K2 H bbr ÷ cubic verdicts to "not decided"; dropping the round, as the protocol says and `h2_read` does, gives its
   numbers exactly (m2).
4. *Setup checks* from the job files (`setup_checks.py`, `setup-checks.txt`): SC1 every runner request in the segments `HTTP/3.0` or
   `HTTP/2.0` over `TLSv1.3` (`HTTP/1.1` the segment poll); SC2 K0 connect S 1.01-1.05 RTT, H 1.95-2.05, H − S 0.93-1.01 in all five
   segments; SC3 no H socket off its block's controller, W's flag per block in the switch log, `bbr` available; SC4 netem drop share
   0.78 % (C1), 0.75 % (E2), **6.23 % (C2: void, as the row says)**, policer 41.3 / 41.1 %, fastest K1 goodput 4.4-4.9 Mbit/s under
   it; SC6 initial window 6 291 456, connection window 15 728 640, `tcp_wmem` 4 194 304, the runner's `tcp_rmem` 33 554 432,
   `tcp_no_ssthresh_metrics_save` 1. SC5 has no `loss3-40` in these jobs (m1).
5. *C2's cause and the fix*: C2's two K3 rows in the segment carry no `segment` (the poll unread): W 8.5 s (round 24, a bbr block),
   H 113 s (round 31). `9ce84d690`'s test passes at `12c6a0093`; with `cellRuns`'s new line reverted it fails ("no K3 once a job has
   announced a segment and this poll is unread"). D1, D2 and E2 hold no K3 row in their segments (E2's 15 and D2's 3 are after
   the job, voids of a server already down).

**B1. W's K2 under `policer-10` passes §8.1.1's 90 s limit, and its two held verdicts on K2 last fall.** §8.1.1, under *Cells*:
"A check past 90 s is void, with that reason." (**source**, the pre-registered rule). Neither the harness (`h3.mjs` waits
`120_000` ms) nor `h2_read.py` applies it. In D1's cubic blocks W's K2 last is 104.3, 106.1, 110.0 and 107.4 s: **every counted
round void**; in D2's, 91.1 s in 1 of 5 (85.5-88.9 s the rest). §8.1's void share, "an arm with more than 2 of 16 rounds void has
no verdict", is not in `h2_read.py` either; at 4 of 4 and 1 of 5 W's K2 has no verdict in either run. So **K2 last W ÷ S (×4.6, ×4.4)
and W ÷ H (×25, ×21) are not verdicts by the rule** (`rederived-void90.txt`). The direction is not in doubt, and the evidence should
keep it as a reading: W did not deliver `usb_cine`'s sixteen frames (1.24 MB) within 90 s in any D1 cubic round, where S took a
median 23.5 s and H 4.4 s (**measured**). K1's W readings (31-54 s) are under the limit and stand. Fix: H2-ARM-EXT-FIX.

**M1. W's K1 under `bbr` lost more checks than the void share allows, so its K1 bbr readings have no verdict, and the slowest are the
ones missing.** W's K1 in bbr blocks: 2 of 7 checks void in D1, 1 of 5 in D2 (and 1 of 2 in each of C1's and C2's record segments),
each "FrameTimeoutError: timeout waiting for frame 37: no byte for 15000 ms", a harness limit that §8.1's void list does not name.
Each is a check that stalled for 15 s, so the survivors' medians (10.3 s D1, 32.3 s D2) are low by construction (censored, not
missing at random). The kept checks fall in two clusters, 2.3-10.3 s and 20.9-66.9 s (**measured**). The evidence's "K1 W bbr ÷
cubic not decided", "W ... 10-32 s under `bbr`" and "The release's `bbr` does not rescue it reliably (10 s in D1, 32 s in D2)" should
say: no verdict (void share), three timeouts of 15 s without a byte, the two clusters. And the plain words: "one 467 kB clip took 33
to 38 seconds" is W under `cubic-restart`, the controller the release no longer uses; the release's own `bbr` took 2.3 to 67 s a
check and stalled out three times in twelve, which is what a phone behind such a policer would see.

**m1. "passes SC1-SC6".** SC5 is read in `loss3-40` (§8.1.1), which none of these jobs ran; SC3's sockets and the switch log's flags are
what confirm the route here. The evidence's table and Result item 1 should say SC1-SC4 and SC6, SC5 not readable in the extension.

**m2. The policer's n and two verdicts on the floor's edge.** §8.1.1 pre-registers 8 rounds an arm and controller a run; the policer
gave 4-6 in cubic blocks (D1 4, D2 5-6) and 6-7 in bbr, so each H ÷ S verdict rests on four or five ratios. D1's K2 last and K2 stall
H bbr ÷ cubic hold by 0.007 and 0.010 inside their floors (−0.573 against 0.566; −0.727 against 0.717), and moved to "not decided" when
one more round was counted (point 3). Both stand by the rule; the evidence should print the floors beside them and say how close.

**Note for the coordinator.** `9ce84d690` (no K3 on an unread poll) is on `claude/h2-arm-build` only, not on `claude/net-check`, which
the host rows due next (BBR-HOST-THREE, TCP-IDLE-ADOPT) drive. Under any lossy profile the old client can run 34 MB fills inside a
segment again. Its merge into `claude/net-check` needs someone allowed to push it before those rows run, and the 90 s void (B1) belongs
in the harness's waits as well as in the reader.
