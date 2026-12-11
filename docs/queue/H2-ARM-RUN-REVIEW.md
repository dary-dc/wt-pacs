state: done
started: 2026-12-11 21:53 UTC
heartbeat: 2026-12-11 21:59 UTC
by: fCjjbdXN
outputs: this file; docs/queue/H2-ARM-RUN-REVIEW/ on claude/work-ledger (rederive.py, rederived-group-a.txt, rederived-group-b.txt, setup_checks.py, setup-checks.txt, floor_recheck.py, floor-recheck.txt); claude/h2-arm-build 4c4d5f4fc, 571b04ab3 (docs/lines/transport.md, one line); fix rows H2-ARM-RUN-FIX and -FIX-REVIEW appended to docs/queue-2026-12-09.md, H2-ARM-EXT's reading put behind the fix. Reviewed: claude/h2-arm-build 930f5b5b8 (h2_read.py, the rows under lab/net-client/rows/h2-2026-12-11/, evidence/h3-fetch.md §HTTP/2 beside HTTP/3), docs/queue/H2-ARM-RUN.md, lab-host/results 20261211-1305-h2r-a1b, -1359-h2r-b1b, -1533-h2r-b2, -2001-h2r-a2c, -2057-h2r-a1d, net-check runs 48788775150, 48797678229, 48815091336, 48864431532, 48873803476. Nothing changed on the reviewed code, nothing run against the host, no PR (none named).
## Resume
2026-12-11 21:59 UTC: **done.** Nothing to resume. Next: H2-ARM-RUN-FIX, then its review.
2026-12-11 21:58 UTC: setup checks re-read from the job files (setup-checks.txt); h2_read's own numbers judged with §8.1.1's across-block floor (floor-recheck.txt). Findings written.
2026-12-11 21:57 UTC: rows equal the five workflow logs; rederive.py run (rederived-group-a.txt, -group-b.txt).
2026-12-11 21:53 UTC: claimed.
## Findings

**One blocker (B1), one major (M1), one minor (m1), one nit (n1), one note for the coordinator.** The rows, every within-block
verdict (H ÷ S, W ÷ S, W ÷ H) and every setup check stand.

**How it was checked (blind).**
1. *The rows against the workflow logs*: the `h3 {...}` lines of runs 48788775150 (A1b), 48864431532 (A2c), 48873803476 (A1d),
   48797678229 (B1), 48815091336 (B2), fetched with `gh api .../actions/runs/<id>/logs`, equal `a1.txt`, `a2c.txt`, `a1d.txt`,
   `b1.txt`, `b2.txt`: 660, 780, 577, 475, 586 lines, `diff` empty. `rcvbufErrors` 0 in all 3 078. Voids inside blocks: 0, 0, 0, 2, 4
   (one arm a check, none systematic); the rest outside the blocks (warm-up, after the job).
2. *The job files*: every file under `rows/h2-2026-12-11/job-*` byte-equal to `lab-host/results`; status.json exit 0 for A1b, A2c, B1,
   B2, exit 5 for A1d (its `far-40` guard, after `clean-40`'s blocks ended; the 16 `other` HTTP/1.1 requests in its access log all
   fall outside the blocks).
3. *My own reader* (`rederive.py`), written from §8.1 and §8.1.1 before I opened `h2_read.py`: a check in a block when its t0 and t1
   both fall inside the switch log's block (no margin; `h2_read` keeps 1 s clear, so my n differ by 0-1 and medians by under 2 %),
   R per round, the median of R − 1, a percentile bootstrap (10 000, numpy seed 1), the floor m = max(2 %, K1 H′ ÷ H's interval) for
   readings within a block, **and for bbr ÷ cubic the floor §8.1.1 names: "S ÷ S across the block types is its A/A and floor"**.
   Every H ÷ S, W ÷ S and W ÷ H median, interval and verdict equals `h2_read`/`w_ratios.py` and the evidence; the medians table in
   the evidence holds (one cell 636 against my 631, the 1 s margin).
4. *Setup checks* from the job files (`setup_checks.py`): SC1 every runner request `HTTP/3.0` or `HTTP/2.0` over `TLSv1.3`
   (`HTTP/1.1` is `h3.mjs`'s own `segment.json` poll); SC2 K0 connect S 1.03-1.11 RTT, H 2.02-2.08 RTT, H − S 0.95-1.06 RTT in
   all eight segments; SC3 every block's runner sockets on its controller only, but A1b's `clean-40` block 1 (bbr 228, cubic 10:
   the void, as the run says), W's flag per block in the switch log, `bbr` available; SC4 drop shares 1.13 / 0.83 % (`loss1-40`),
   2.35 / 2.41 % (`loss3-40`), K3's H fill 34.5-35.8 Mbit/s cubic, 32.3-33.9 bbr, `far-40`'s minrtt 100-158 ms above `clean-40`'s;
   SC5 ×0.55 and ×0.34; SC6 6 291 456 / 15 728 640 B, `tcp_wmem` 4 194 304, the runner's `tcp_rmem` 33 554 432,
   `tcp_no_ssthresh_metrics_save` 1. All pass.

**B1. The bbr ÷ cubic verdicts use the wrong floor, and three held verdicts in the evidence change.** §8.1.1 *Order, n and the rule*:
"Across blocks, R = (X ÷ S of its round) in one block type against the same in the other, the statistic the ratio of their medians − 1
with both resampled; S ÷ S across the block types is its A/A and floor." (**source**, the pre-registered rule). `h2_read.py`'s
`readings()` computes S's bbr ÷ cubic and reports it as "(A/A)", but judges every bbr ÷ cubic (and S-stock ÷ S) with `m`, K1's
H′ ÷ H floor of the cubic blocks: `verdict(r[1], r[2], m, f"{arm} bbr")`. H2-ARM-BUILD-REVIEW did not catch it. In `clean-40` that floor
is 0.22 and 0.41 where S's own is 0.02-0.09; in `far-40` run 1's K2 stall it is 0.02 where S's own reaches +0.95. With
`h2_read`'s own numbers and the rule's floor (`floor-recheck.txt`):
* `clean-40` K1 W bbr ÷ cubic: **W bbr better** in both runs (−39 % [−49, −16] m 0.09; −49 % [−55, −45] m 0.04); the evidence says
  "not decided".
* `clean-40` K3 H bbr ÷ cubic: **H bbr worse** in both (+6.4 % [+2.3, +7.6] m 0.02; +4.5 % [+2.8, +8.0] m 0.024); `read-clean-40.json`
  says tie, the evidence is silent. BBR's 34 MB fill a few percent slower for HTTP/2 at the cap.
* `far-40` K2 stall H bbr ÷ cubic: **not decided** (run 1 −88 % [−100, −84] against S's A/A [−4, +95]); the evidence and Result item 3
  say "H bbr better" in both. `clean-40`'s stall verdict stands.
* Held ties that fall to "not decided": `clean-40` K0, K2 last, K3 frame 0 H bbr ÷ cubic and K3 W bbr ÷ cubic; `loss1-40` K0, K1 H and
  K2 last W bbr ÷ cubic; `loss3-40` K0 H bbr ÷ cubic. Group B's "nothing better or worse" stands.
Fix: H2-ARM-RUN-FIX (its brief in `docs/queue-2026-12-09.md`).

**M1. `clean-40` is not loss-free.** netem dropped 12.09 %, 12.28 % and 13.69 % of the segment's packets in A2c, A1d and A1b
(`seg-0-clean-40-qdisc.txt`, its `limit 667`), against 0 in `far-40` (`limit 1000`) and 0.8-2.4 % in the loss profiles, where the random
loss is most of it. The profile has no random loss, so these are queue overflows (**derived** from the counters). Which checks took them
is not read; a 467 kB K1 is about 320 packets, under the 667-packet queue, so the 34 MB K3 fills are the likelier source (**theory**).
SC4 reads only K3's goodput in `clean-40`, so nothing voids, but the evidence's Reading ("Without loss, our WebTransport under
`cubic-restart` is the slowest arm") and the plain words ("Without loss the rule does decide") should name `far-40` or the queue drops.

**m1. Text left from the afternoon.** In `evidence/h3-fetch.md` §HTTP/2 beside HTTP/3: *Fixtures and limits* "`dbts_b1` (K3, ran only in
the void `clean-40`)" (it ran in A1d and A2c) and the runners "Azure centralus, AWS us-east-1, Azure westus" (Azure eastus ran A2c and
A1d); *Reading* "`clean-40` (void) has 541-727 ms of stall" (the void segment's; the two valid runs: S 396-399, H 263-268 ms);
*By the rule* "every segment of B1, B2 and A1's `far-40` passes" (A1d's and A2c's too).

**n1.** SC5's "×0.45-0.59" is the raw medians' ratio; §8.1.1's statistic (each ÷ S of its round) gives ×0.34-0.55. Both pass ×0.7.

**Note for the coordinator (not in the fix).** The rule's floor is additive on a ratio: once m ≥ 1, an interval wholly below 1 is a
"tie" (`loss3-40` K1 W bbr ÷ cubic −78 % [−89, −57] reads tie under m 1.83). The run says the rule cannot decide under loss (Result
item 6); a symmetric floor on the log of R (1 ÷ (1 + m) − 1 below) would stop the artefact but not make those readings decided:
a protocol change for a later run, not this one.

## Result

1. **B1, a blocker**: `h2_read.py` judges every bbr ÷ cubic with K1's H′ ÷ H floor; §8.1.1 makes S's own bbr ÷ cubic the floor. By
   the rule `clean-40` K1 W bbr ÷ cubic is **better** in both runs (not undecided), `clean-40` K3 H bbr ÷ cubic **worse** (+4.5 %, +6.4 %,
   not a tie), `far-40` K2 stall H bbr ÷ cubic **not decided** (not better), and eight held ties fall. Fix rows H2-ARM-RUN-FIX and
   -FIX-REVIEW appended; H2-ARM-EXT's verdicts wait for the fixed reader.
2. **Reproduced**: the rows equal the five workflow logs line for line, the job files equal `lab-host/results`, every H ÷ S,
   W ÷ S and W ÷ H verdict and every medians-table cell re-derived and equal, SC1-SC6 pass in all eight segments.
3. **M1**: `clean-40` lost 12.1-13.7 % of its packets at netem's 667-packet queue, unreported. **m1**: four stale lines in the
   evidence. **n1**: SC5's ratio from raw medians.
4. **Fixtures and limits** (as the run's): `usb_cine` (64 frames, lossy-sourced: a function check), `usb_cine-q8-g8`, `dbts_b1` (K3,
   `clean-40` only); one host of about 53 Mbit/s and two CPUs, every profile under its cap; GitHub-hosted runners (4 vCPU, headless
   Chromium 141, software decode), group A on Azure eastus and westus, group B Azure centralus and AWS us-east-1; netem, not a radio;
   5-14 rounds a block. My bootstrap is numpy's, not `h2_read`'s `random`: intervals within about 0.01 of `h2_read`'s (the generator and the 1 s margin).
5. **Owner**: nothing to decide.

**For the owner, in plain words**: the race's raw numbers are right: I rebuilt them from GitHub's own logs and the lab machine's files
and every HTTP/2-against-HTTP/3 comparison came out the same. One part of the scoring was not done the way we agreed in advance. When
we compare a server running BBR against the same server running CUBIC, the agreed yardstick for "is this difference real" is how much
the untouched HTTP/3 server drifted between those same two periods. The reading program used a different, wider yardstick instead.
With the agreed one, three conclusions move: our WebTransport with BBR is clearly faster than with CUBIC on the clean link too (not
only on the long-delay one); HTTP/2 with BBR is a few percent slower than with CUBIC on the big 34 MB download; and "BBR removes
HTTP/2's pauses on the long-delay link" is no longer proven, because in one run the HTTP/3 server's own pauses varied too much. I also
found that the "clean" simulated link dropped about one packet in eight when its queue filled, which the write-up did not mention.
A follow-up row fixes the scoring and the text; nothing for you to decide.
