# HOST-CEILING-FIX-REVIEW

state: done
started: 2026-12-09 05:26 UTC
heartbeat: 2026-12-09 05:28 UTC
by: grTRrNSW
outputs: findings below; docs/queue/HOST-CEILING-FIX-REVIEW/mutants.txt. Nothing pushed to claude/host-ceiling (its line doc
still says "its review due": HOST-TOOLS-GATHER, or the next row on that branch, writes "reviewed, no blocker"); no PR, nothing merged.

## Resume

2026-12-09 05:26 UTC: claimed (first due row in table order: the 11-30 and 12-05 files have only held, local or the owner's rows left;
TRANSPORT-HOST-PROGRAM-FIX's not-before is 05:40; HOST-CEILING-FIX done 04:43, over 20 minutes).
2026-12-09 05:28 UTC: done; nothing left to resume.

## What was checked, against the rows (a session that wrote neither HOST-CEILING-FIX nor HOST-CEILING-REVIEW)

* **B1, the numbers**: the lost datagrams down recomputed from the raw rows (`HOST-CEILING/run1-4`, host_sent_datagrams
  minus datagrams_unique) against the host's `SndbufErrors` (**measured** rows, **derived** shares): at 50 offered the five
  tests with loss count 175 of 175, 348 of 353, 264 of 265, 234 of 237, 110 of 110 (0.99-1.00); at 100 the shares are
  0.03-0.13, at 150 0.09-0.28, so 72-97 % of the excess at saturation is uncounted on both sides, as the page now says.
  The page's "up to 0.85 % at 50" is run 2's 353 of 41 666 (0.847 %); "43 datagrams in one of the four 25 Mbit/s tests with
  loss" is run 1 round 1. Per-region RTT medians (113.65-114.91 us-east-1, 142.57-144.44 southcentralus, 158.37-160.9
  westus3) match the review's re-read and the runs' region lines; `rmem_max` 4 194 304 is run 3's (us-east-1) alone.
* **B1, the source**: the quoted block is verbatim Linux v6.12 `net/ipv4/udp.c` (fetched from the v6.12 tag, lines 984-991,
  `udp_send_skb`); **sourced**, the host's kernel version still not checked against it, as the page says.
* **B1, the places**: the evidence page's Bound, down, Where the cap sits and Verdict; `lab-host.md` §8 and
  `docs/lines/transport.md` (a dated "corrected 12-09 from 'at the host'" clause each); HOST-CEILING's Result and plain words
  (a dated correction line each, the old text kept). The evidence page keeps the old text verbatim in §Correction. Closed.
* **m2**: each new test fails on the review's surviving mutant and passes unmutated (mutants.txt, **measured**); four more
  mutants killed. **n1, n2**: in the fixtures and the results table. Closed.
* **Nothing else changed**: `git diff 65104f87d origin/claude/host-ceiling` past 3c8274f48 touches only the three docs and
  `ceiling_test.py`; on the ledger only HOST-CEILING.md, HOST-CEILING-FIX.md and its mutants.txt. No number in the results
  table moved but the RTT row's per-region split.

## Findings

* **No blocker.** B1, m2, n1 and n2 closed.
* **n1**: "account for all the lost datagrams at 50 Mbit/s offered" overstates by 9 of 1 140 (the parenthetical 0.99-1.00 is
  right); "almost all" would be exact.
* **n2**: at 25 offered, three of the four tests with loss (12, 26 and 4 datagrams; runs 3 and 4) show no host counter: loss
  below the cap that, like the excess at saturation, is uncounted on both sides. The page names only the counted 43. It
  does not move the verdict; it says below-cap loss is not all the host's queue.
* **n3**: two mutants survive the new tests (mutants.txt): the steady window skipping one more bin (the synthetic steady
  bins are uniform) and `abs()` in `delta` (equal for counters that only rise). Neither was asked; noted for a later touch.
* The full `scripts/gate.sh` not run (as the fix said, it stops at its prerequisites in this container); the comment
  budget and the link check run on the changed files, both ok.

## Result

* **Verdict**: HOST-CEILING-FIX closes the review's blocker and its minors; the corrected numbers reproduce from the raw rows
  and the kernel quote is verbatim. Three nits, none blocking. `claude/host-ceiling` is ready for HOST-TOOLS-GATHER.
* **Fixtures and limits**: as HOST-CEILING's (the lab host, 2 vCPU; four GitHub-hosted runners, westus3 twice,
  southcentralus, us-east-1; 02:53-03:16 UTC one night; nothing over 150 Mbit/s offered; no phone, no radio). This review ran
  nothing against the host and held no lock; it re-read the committed rows only.
* **For the owner, in plain words**: the correction to the lab host's write-up is right. Re-counting the lost packets from
  the raw logs gives the same picture the fix now describes: the roughly 53 megabits a second limit sits outside the host in
  both directions, and the host itself only drops a handful of packets in short bursts. The two new tests do catch the two
  mistakes they were written for. Small wording points remain (one "all" that is really 99 %, and a few lost packets at low
  rate that the host did not cause), none of which changes the conclusion. No decision is asked of you.
