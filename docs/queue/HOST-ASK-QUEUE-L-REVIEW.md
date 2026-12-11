# HOST-ASK-QUEUE-L-REVIEW

state: done
started: 2026-12-11 00:33 UTC
heartbeat: 2026-12-11 00:35 UTC
by: 4THoMCJQ
outputs: claude/work-ledger: this file; raw rows in docs/queue/HOST-ASK-QUEUE-L-REVIEW/ (blind.py, written from the form-L protocol without reading analyze.py or assign.py; aa-switch.jsonl, l-switch.jsonl from origin/lab-host/results jobs 20261210-2333-askql-aa and -askql-l; job-149605603596-rounds.txt, the round lines of the runner's job log fetched from the GitHub API, run 48673559374; rederived.txt at margins 1000, 0 and 3000 ms). Nothing run against the host, no branch of the row's touched, no PR, no fix row (no blocker); docs/lines/transport.md not edited (T3's verdict stands as the row wrote it).
## Resume
2026-12-11 00:33 UTC: claimed (HOST-ASK-QUEUE-L done 00:29; first due row: the 11-30 and 12-05 files are closed, this file's earlier rows are taken, done or waiting).
2026-12-11 00:35 UTC: done. Next: nothing for this row; the minors below are for whoever next edits docs/transport/evidence/host-ask-queue.md (the decode-failure row the evidence asks for).

## Inputs read

* The brief (docs/queue-2026-12-09.md: "blind, as HOST-IW-REAL-REVIEW"), HOST-ASK-QUEUE-L's §Protocol for form L (dated 12-10 20:41, before the rows)
  and Result; claude/host-ask-queue 756382bed against 995014744 (the evidence, docs/transport/design.md's line, docs/lines/transport.md T3).
* **Rows from their sources, not the row's copies**: the runner's job log from the GitHub API (job 149605603596, us-west-2, kernel 7.0,
  rmem_max 4 MiB, tcp_connect_ms 206.0-218.0); the host's status.json, profile.csv, qdisc.txt and switch logs from origin/lab-host/results
  (both jobs exit 0, not timed out, at b73116006; the deploy 20261210-2332-askql-deploy on the 621caeaa5-stats image). The row's copies of
  the switch logs are byte-equal to the host's; its l-rows.txt holds the same 296 checks.

## Findings

**Reproduced (measured, re-derived blind).** Both profiles valid by the protocol: applied before the first slot and cleared after the last
(aa 23:34:35.8 < 23:34:41.8, 23:43:20.3 < 23:43:25.6; l 23:43:41.5 < 23:43:48.1, 00:13:04.8 < 00:13:10.2 UTC), netem drops 210 and 1 090.
blind.py (a check placed only whole and 1 000 ms clear of both slot ends; per-block medians; paired (X-P)/P; median over blocks; 10 000
block resamples, seed 1) gives the evidence's numbers: 296 checks, 126 placed (P 28, R 40, W 35; A/A P 11, PP 12); 8 complete blocks for the
jumps (block 7's P slot placed none: its two checks ran across the switch and into the end margin), 3 A/A blocks (F 2); R-P J1 -70.4 %
[-94.9, -42.6], J3 -58.4 % [-79.7, -42.8]; W-P J1 -60.6 % [-85.1, -27.5], J3 +0.8 % [-83.8, +89.0]; A/A J1 +173.5 % [-43.3, +344.3], J3
+5.4 % [-64.9, +27.8], F +96.7 % [+13.0, +180.4]; every other fill line but one (n1); R's J1 fill >= 1.04 x P in 2 of 8 blocks; no afterFill;
no RcvbufErrors rise; the failed checks: R 2 placed (r154 block 7 J3 "frame 3 of its group did not decode", r159 block 8 J1 "frame 2"), P 0,
W 0, and two handshake failures (r72, r125) that start within 1.6 s of a slot's end and run across the switch: dropped, rightly. The spread
claim holds: P's block medians on L J1 1 348-14 721 ms (x10.9), on N 634-809 (x1.28), F on N 3 609-3 916 (x1.09). The same at margins 0 and
3 000 ms: every A/A spread stays above every gain, R's two failures stay placed. **The verdict, a tie that keeps P, refused first on
failed checks, no longer provisional, follows from the rule as written; no document moves a default or claims a wire change. No blocker.**

* **m1: the N clause in design.md and T3 still reads "no fill (cost) above +3 %"**, the phrase review m3 corrected: the evidence now says a
  small fill cost, about +3 %, is measured for R after a near jump (J3 +2.7 % [+0.9, +4.5]) and that N's A/A could not see a +3 % cost; the
  two summary lines were edited on 756382bed but keep the old phrase. One clause each.
* **m2: the slot length was under-derived, and the evidence's "checks of 5-30 s" understates it.** The protocol derived the longest check at
  ~8.2 s (x2.5 = 21 s < 60 s); measured, checks ran 3.4 to 46.9 s (median 7.8, p90 18.6), and 170 of 296 (57 %) placed nowhere, which is why
  the A/A tightened to 4 blocks delivered 3 (F 2) and block 7 fell out. The evidence states the counts and asks for longer slots; it should
  name the derivation as the cause, with the measured lengths, so the next form-L protocol sizes slots from them (90-120 s, *derived*).
* **n1: R's J3 fill interval: [-60.5, -20.4] in the evidence, [-56.3, -20.4] blind** (the same eight block values; a different bootstrap draw
  order at n = 8). The interval excludes 0 either way; no clause turns on it.
* **n2: the prediction is not scored.** The protocol predicted jumps x0.2-0.6 for R and W on L: R's J1 x0.30 and J3 x0.42 fall inside, W's
  J1 x0.39 inside, W's J3 x1.01 outside. One line in the evidence.

## Result

1. **The measurement is sound and reproduced** (measured; fixtures: the lab host on the 621caeaa5-stats image, `lte-40` on the server's
   egress, its 40 Mbit/s binding under the path's ~53 Mbit/s, *derived*; one GitHub-hosted 4-vCPU runner in us-west-2, 206-218 ms TCP
   connect, software GL and decode; dbts_b1-q8-g8 only; 60 s slots, 9 blocks, 4 A/A blocks of which 3 placed; one way, IPv4; no phone, radio
   or real LTE queue). Every number re-derived from the job log and the host's logs.
2. **The verdict stands**: a tie, P kept, R refused on two decode failures; no default or wire moved. No blocker, no fix row.
3. Minors for the next edit: m1 (design.md and T3 keep N's "no fill above +3 %"), m2 (slots sized from a check length 2-5x too short),
   n1 (one bootstrap bound), n2 (the prediction unscored).
4. For the coordinator: the decode-failure row the evidence asks for is the one that matters; its form-L rerun wants slots of 90-120 s.

In plain words, for the owner: I redid this run's arithmetic from the raw logs without looking at its analysis script, and got the same
numbers. On the simulated busy mobile link, ranked streams again brought a jumped-to frame up two to three times sooner, but twice they
delivered a frame the decoder could not decode, which today's design never did; by the rule written beforehand that alone refuses them, so
today's design stays, as the run said. Two things for the record: more than half the checks were thrown away because they took much longer
on this link than the plan assumed and ran over the edge of their time slot, which is why the control run was too thin to judge any gain;
and two summary lines still repeat an older "no download cost above 3 %" that the last review had corrected. Nothing needs your decision.
