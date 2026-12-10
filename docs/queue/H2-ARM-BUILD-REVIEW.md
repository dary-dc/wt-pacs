state: done
started: 2026-12-10 23:34 UTC
heartbeat: 2026-12-10 23:38 UTC
by: 6Y7Y7jC1
outputs: findings here; docs/queue/H2-ARM-BUILD-REVIEW/ (mutants.txt, mut.py, netlog-check.txt); claude/h2-arm-build aa24a713a (docs/lines/transport.md, one line); nothing merged, nothing run against the host
## Resume
2026-12-10 23:38 UTC: done. Nothing to resume. Next: the coordinator reinstalls the helper from claude/h2-arm-build (route-bbr); H2-ARM-RUN with M1 and M2 below.
2026-12-10 23:36 UTC: reading done for h2.py, h3.py, h2_read.py, the K cells; h2Windows checked on a real Chromium net log (right). Next: run the tests, mutate, a held() check with the core split over jobs, write the findings.
2026-12-10 23:34 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; HOST-ASK-QUEUE-L running; H3-ASK-FILL-RUN-REVIEW waits on a blocked row; TCP-WAYS-RUN's host is held; this row next: H2-ARM-BUILD done 23:13, claude/h2-arm-build unmoved since 23:12). Next: read claude/h2-arm-build against §8.1.1 and the build's status file; run its tests; mutate.
## Result
Read: claude/h2-arm-build db682c908..96cda9a97 (17 files) against docs/transport/delivery-prior-art.md §8.1.1 as that branch has it. Fixtures: this
container (Python 3.13, Node 22, Playwright 1.63.0's Chromium 158.0.8127.88); no host, no nginx, no runner; egress-profile_test.sh not run (no `ip`
here; the build's namespace run on a runner taken as written).
1. **No blocker.** Job, helper verb, K cells and reader match the protocol; product untouched (no diff under server/, client/, deploy/); comment budget
   ok; h2_test, h2_read_test, h3.test pass. h2Windows read Chromium 158's own net log right (initial window 6 291 456 B, connection 15 728 640 B; netlog-check.txt).
2. **M1, one job a run.** The core needs several jobs (3 300 s cap), the reader one job per ROWS. Passing all jobs at once makes every verdict "not
   decided" (held() over {clean-40} and {loss1-40} runs, reproduced); per job, far-40's SC4 passes silently when clean-40 is in another job (reproduced:
   no SC4 failure), and SC5 covers only the job holding loss3-40. For H2-ARM-RUN: the same job grouping in both runs, clean-40 and far-40 in one job;
   one h2_read.py call a group; name that SC5 then speaks for its own job's bbr blocks only (SC3 still checks every H socket's controller).
3. **M2, K2's stall counts slow start** (**derived**): from 14.5 kB (H) or 12 000 B (S) to the ~750 kB BDP is ~6 round trips, each a burst of
   under 25 ms then idle to the acks, so 4-5 gaps over half the RTT: about 0.4-0.8 s a K2 at 114-178 ms, in every profile. So "both near 0" clean
   and the build's "clean stalls give no verdict" do not hold. For the run: report clean-40's stall as the slow-start baseline beside the loss
   profiles' and say their H ÷ S includes it; no stall verdict read as recovery alone.
4. **m1**: W ÷ S and W ÷ H, which §8.1.1 says are reported with the rule's verdicts, are not in the reader (W bbr ÷ cubic is); the run computes
   them by §8.1's rule. **m2**: 4 of 15 mutants survive (far-40's 90 ms bound, SC5 passing with no reading, the floor's A/A arm, the qdisc file
   kept; mutants.txt). **m3**: SC3 passes a block kind with no runner socket sampled (`if shown and`), and `tcp_available_congestion_control` is
   logged, not read.
5. **n1**: segment.json names the old block during a switch, so a 34 MB K3 can start before a stock block and load the link into its first seconds
   (its own check is dropped; the neighbours are not). **n2**: SC2's reason does not name S's first flight; the run reads it from out.txt.

**For the owner, in plain prose.** A second session read the HTTP/2-against-HTTP/3 test before it runs and found nothing that would give a wrong
answer. The congestion-controller switch reaches only the test machine's address, the browser's HTTP/2 settings are read correctly (checked against
a real browser log), and the checks that must pass before any comparison counts are in place. Two things matter for the run. First, the test is
too long for one host job, so its pieces must be read in matching groups, or the reader says "not decided" everywhere. Second, the "stall"
reading for the sixteen-file cell also counts the pauses of a connection's normal start-up, so it will not be near zero on a clean link. Both
are handled when reading; neither needs a rebuild. Nothing was measured and nothing needs your decision.
