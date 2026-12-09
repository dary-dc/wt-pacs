# HOST-CEILING-REVIEW

state: done
started: 2026-12-09 04:16 UTC
heartbeat: 2026-12-09 04:21 UTC
by: CjabdkUp
outputs: findings below; the re-read in docs/queue/HOST-CEILING-REVIEW/ (reread.py, reread-out.txt, down-loss-vs-sndbuf.txt, jobs.txt); one blocker (B1), so HOST-CEILING-FIX and HOST-CEILING-FIX-REVIEW appended to docs/queue-2026-12-09.md. Nothing pushed to claude/host-ceiling; no PR, nothing merged.
## Resume
2026-12-09 04:17 UTC: claimed (TRANSPORT-HOST-PROGRAM, first in table order, skipped: its input HOST-SERVER-STATS moved at 04:08, under the procedure's 20 minutes). Next: the re-read.
2026-12-09 04:21 UTC: done. The four net-check jobs' logs fetched (gh api .../actions/jobs/<id>/logs; ids in jobs.txt) and the host's answer read from lab-host/results; the rule re-implemented without read.py; findings below.

## What was re-read, blind

* **Rows**: the 26 JSON lines of each of the four job logs (jobs 148005575422, 148008137927, 148010869054, 148013569197; runs
  48216498361, 48217252658, 48218058133, 48218860791, all `success`) are byte-identical to HOST-CEILING/run1-4; the host's
  `lab-host/results:results/20261209-0252-ceiling/files/server.jsonl` (status.json exit 0, commit 65104f87d, 02:52:31 to
  03:32:32) is byte-identical to HOST-CEILING/host-server-20261209-0252.jsonl, 104 rows.
* **The rule**, re-implemented from the protocol's text (reread.py; output reread-out.txt), reproduces every headline number
  (**measured**): UDP down 52.95 (52.47-53.16), up 52.905 (52.15-53.47); TCP down 46.85 (39.39-51.07, 8), up 44.645
  (32.41-49.07, 8); 800 of 800 echoes; down carried at 1 % up to 50 in all four runs, up only to 25; host CPU at 150 offered
  53.6-77.6 %. The protocol's commit (aadeebdb2, 02:51:52) precedes run 1's (9af63afa2, 02:52:48). The host sender's
  congestion control is cubic (`lab-host/results:results/20261208-1832-kernel/out.txt`), so "one cubic flow" holds both ways.
* **The tool**: `ceiling_test.py` passes (4 of 4) at 65104f87d; the comment budget passes. Four mutants of ceiling.py run by
  this review: pacing x2 killed, unique-count collapse killed; **the steady window over all bins survived** (`Bins.summary`
  reading `bins[0:]`), **the error counters' delta sign flipped survived** (`delta`).

## Findings

* **B1 (blocker): the down bound is not the host's own egress; the ~53 Mbit/s cap lies beyond the host's kernel both ways.**
  The kernel counts a datagram the device or queue refused, silently, in `udp_send_skb` (Linux v6.12 `net/ipv4/udp.c`, quoted
  verbatim: `err = ip_send_skb(sock_net(sk), skb); if (err) { if (err == -ENOBUFS && !inet_test_bit(RECVERR, sk)) {
  UDP_INC_STATS(sock_net(sk), UDP_MIB_SNDBUFERRORS, is_udplite); err = 0; } }`), so the evidence page's **theory** is now a
  sourced fact, and the rows show what it covers (down-loss-vs-sndbuf.txt, **derived**): at 25 and 50 offered the host's
  `SndbufErrors` equal the lost datagrams (shares 0.99-1.00: 43 of 43, 175 of 175, 348 of 353, 264 of 265, 234 of 237, 110
  of 110), but at 100 offered they are 3-13 % of the lost (1 258 to 5 341 of about 39 700) and at 150 9-28 % (7 083 to 21 526
  of 73 900 to 80 100). The rest, 72-97 % at saturation, left the host's IP layer and never reached the runner's socket with no
  counter rising on either side: the same unseen cap the up direction shows (52.15-53.47, no counter). So: **the cap is
  outside both kernels, each way, at about 53 Mbit/s** (the provider's shaping of either machine or the path, not told apart);
  the host's queue adds **burst drops below the cap**, from 25 Mbit/s offered (not from 50, as the page says) up to 0.85 %
  at 50. The rule's step 3 ("host if the host's did") read literally gave the page's attribution; the rows contradict it.
  Wrong in: the evidence page's "Bound, down" paragraph and verdict sentence, `lab-host.md` §8 and the transport line if they
  repeat it, and HOST-CEILING's Result and plain words ("What limits the host's sending is the host's own network allowance,
  not the path"). It matters downstream: TRANSPORT-HOST-PROGRAM should not rank host-side tuning (queue length, qdisc) as a way
  to raise the ceiling, while burst loss below it is a real question for pacing and GSO.
* **m1**: the protocol was written by the session that ran it, with no prediction per cell (`docs/agents/reviews.md` §Who does
  what asks for both). Not re-run for it: a path characterisation whose numbers reproduce; noted for the next protocol.
* **m2**: the two surviving mutants above sit under the verdict: the TCP steady median (a headline) and the counters' delta
  (the bound). A test each: `Bins.summary` on a synthetic series (slow start and the partial last bin left out), `delta` on
  rising counters.
* **n1**: the fixtures say the runners' `rmem_max` is 1 048 576; run 3 (us-east-1, an AWS kernel 7.0.0-1018-aws) logged
  4 194 304. **n2**: us-east-1's echo median is 113.65 and 114.91 (two rounds); the Result gives 113.7 alone.

## Result

* **Verdict**: the numbers stand, re-read from the job logs and the host's answer and reproduced by an independent reading:
  about 53 Mbit/s each way over UDP, 45-47 over one TCP flow, 113-161 ms RTT, no loss at rest. **One blocker**: the bound
  down is misattributed to the host (B1); fix rows appended. Minor: m1, m2; nits n1, n2.
* **Fixtures and limits**: as HOST-CEILING's (the lab host, 2 vCPU; four GitHub-hosted runners in westus3 twice,
  southcentralus, us-east-1; 02:53-03:16 UTC one night; nothing over 150 Mbit/s offered; no phone, no radio). This review ran
  nothing against the host; the kernel source read is v6.12's, the host's kernel version not checked against it.
* **For the owner, in plain words**: the lab host's measured ceiling is right: about 53 megabits a second each way, 45-47 for
  one ordinary TCP download. One explanation in the write-up is wrong. It says the host itself is what stops downloads at 53;
  the counters show the host drops only a small part of the excess (and a few packets in bursts even below 53), while most of
  it disappears somewhere between the two machines, just as uploads do. So the limit is outside the host in both directions,
  and tuning the host's network settings would not raise it; renting a faster host for questions above 50 still would. The
  write-up gets corrected by a small fix row; no decision is asked of you.
