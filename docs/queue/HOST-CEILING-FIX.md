# HOST-CEILING-FIX

state: done
started: 2026-12-09 04:41 UTC
heartbeat: 2026-12-09 04:44 UTC
by: heAGMTaS
outputs: claude/host-ceiling ac83ae184 (docs/transport/evidence/host-ceiling.md: Bound, Verdict, fixtures, §Correction with the kernel quote; docs/design/lab-host.md §8; docs/lines/transport.md), be772bb41 (lab/host/ceiling_test.py: two tests); claude/work-ledger: docs/queue/HOST-CEILING.md (two dated correction lines, the old text kept), docs/queue/HOST-CEILING-FIX/mutants.txt, this file. Nothing run against the host; no PR, nothing merged.
## Resume
2026-12-09 04:41 UTC: claimed (first due row in table order: the 11-30 and 12-05 files have none; TRANSPORT-HOST-PROGRAM-REVIEW skipped, its input moved at 04:30, under the procedure's 20 minutes). Next: on claude/host-ceiling, B1 corrected in place in docs/transport/evidence/host-ceiling.md (Bound, Verdict), docs/design/lab-host.md §8, docs/lines/transport.md; m2's two tests in lab/host/ceiling_test.py, each run against its mutant; n1, n2 in the fixtures; then HOST-CEILING's Result here (a dated correction line, the old text kept).
2026-12-09 04:42 UTC: docs pushed (ac83ae184), tests pushed (be772bb41), mutants run. Done; nothing left to resume. Next: HOST-CEILING-FIX-REVIEW (a session that wrote neither).
## Result

* **B1 closed** on `claude/host-ceiling` `ac83ae184`: the evidence page's Bound, down and Verdict now say the ~53 Mbit/s cap lies
  outside both kernels each way (provider shaping of either machine or the path, not told apart), the host's queue adding only
  burst drops below it (all the loss at 50 offered, 5 tests, up to 0.85 %; 43 datagrams in one 25 Mbit/s test); the old text
  kept verbatim in a dated §Correction with the kernel's counter quoted from Linux v6.12 `net/ipv4/udp.c` `udp_send_skb`
  (**sourced**, re-read by this row at lines 984-991; the host's kernel version not checked against it) and the review's
  `down-loss-vs-sndbuf.txt` as the per-test proof (**derived**). `lab-host.md` §8 and `docs/lines/transport.md` corrected the same
  way; HOST-CEILING's Result and plain words carry dated correction lines, the old text kept.
* **m2** (`be772bb41`): `test_steady_window_leaves_out_slow_start_and_the_last_bin` and `test_delta_counts_what_rose`; each fails on
  the review's surviving mutant and passes unmutated (`HOST-CEILING-FIX/mutants.txt`, measured; two more summary mutants killed
  too). The whole file 6 of 6 ok; the comment budget passes. The full `scripts/gate.sh` not run: it stops at its prerequisites in
  this container (no built WASM client, as HOST-CEILING found); the steps this change touches were run by hand.
* **n1, n2** in the page's fixtures: `rmem_max` 4 194 304 on run 3's us-east-1 runner; RTT medians given per region, both rounds.
* **Fixtures and limits**: as HOST-CEILING's; nothing re-run against the host, no number changed.
* **For the owner, in plain words**: the write-up of the lab host's ceiling now says what the counters show: the roughly
  53 megabits a second limit sits outside the host in both directions, somewhere in the provider's network or on the path, and
  the host only drops a few packets in bursts below it. So tuning the host would not raise the ceiling; a faster rented host
  still would. Two small tests now guard the two pieces of the measuring tool that the review found unguarded. No decision is
  asked of you.
