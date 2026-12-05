state: done
started: 2026-12-05 23:26 UTC
heartbeat: 2026-12-05 23:42 UTC
by: bn4Au8Gh
outputs: findings in this file, from claude/revisit-cost 91bb2fc80; the re-run's rows docs/queue/REVISIT-COST-REVIEW/rerun-g8-S-2026-12-05.jsonl; REVISIT-COST-FIX and -FIX-REVIEW appended (blocker B1); not merged
## Resume
Done 2026-12-05 23:42 UTC. Nothing to resume. One blocker: REVISIT-COST-FIX and REVISIT-COST-FIX-REVIEW appended to docs/queue-2026-11-30.md.

## Findings


Read from claude/revisit-cost 91bb2fc80: docs/client/evidence/revisit-cost.md, lab/revisit-cost/run.mjs and summary.mjs, the 336 rows.

* Protocol before rows: holds. §1 committed 20:29:31 (3d4be6970) and never changed after (git diff 3d4be6970..91bb2fc80 on the file adds §2 and §3 only); the first row is stamped 20:38:52, round 0 of the pilot.
* Split sums: hold. Every counted K and M row (222) has its parts summing to its total exactly (max difference 0), no negative part; the parts are differences of the same stamps, so this is by construction.
* Medians, ratios, read share, A/A: re-derived from the rows; every number in §2's first table, the A/A 0.016, the ratios 1.30, 1.37, 1.20, 0.97, x3.43, and the void and arm-not-held counts (10, 6) match.
* **B1 (blocker, confirmed by the re-run below): cell S's reading is wrong at G = 8 and understated at G = 1.** The rows record, per step, whether the frame was decoded before its step (decodedBefore). Counting only steps whose frame was not (the reader truly waited for it), per pass, median: G = 1 cache 0 steps, wire 26 (p50 320 ms each, about 8.4 s a pass); G = 8 cache 3 (p50 85 ms, about 0.3 s a pass), AA 4 (94 ms, 0.31 s), wire 4 (p50 2686 ms, p90 3179, about 10.3 s a pass). So from the wire a fast scroll back at G = 8 stalls about 2.7 s four times a pass; from the cache it does not. The doc's "G = 8 waits on about 10 steps whatever the source (p90 63 to 69 ms)" and Result item 5 and the owner's paragraph ("does not help at all in the middle of a group of eight") come from the 50 ms count, a threshold chosen at the summary, which at G = 8 counts mostly paint delays on frames already decoded (166 of cache's 227 waits, 74 of wire's 158) and whose p90 cannot see 4 stalls in 49 steps. At G = 1 the cache's 6 waits are all on frames already decoded (paint on a busy host), none a wait for a frame. Fix: report S by the steps that waited for their frame (decodedBefore false), their count and total time a pass; rewrite T5 and the premise: a faster store is not the lever (the read is under 4 %), but keeping the frames is, for a fast scroll back at both G (about 8 to 10 s a pass saved on LTE on this host); correct Result item 5, the owner's paragraph and docs/design/client.md's moved line.
* M1: 852 MB is 3.2 times 256 MiB (268.4 MB), not 3.3 (852 / 256 mixes MB and MiB).
* M2: the six excluded G = 1 S cache rows (pilot, old check) waited 4, 4, 4, 3, 13, 4 by the 50 ms count against a median 6 counted; excluding them does not move the reading. Say so in deviation (2).
* M3: K's arms in §1's table list `memory`, but the harness runs memory in M only (one per G, as §1's bullet says); the table should say so.
* M4: the brief names `docs/client/design.md` §4 Open; the line moved is `docs/design/client.md` §4 (the cache), which is where the subject lives; `docs/client/design.md` says nothing of it. Not a blocker; the fix may add one line there or leave it.

## The re-run (measured, 2026-12-05 23:37 to 23:45 UTC)

Cell S at G = 8, three rounds (FIRST=100) of cache, AA and wire, interleaved by lab/order.mjs, on claude/revisit-cost 91bb2fc80's harness unchanged: `TREE=. DIR=demo-series GS=8 CELLS=S RUNS=3 FIRST=100 taskset -c 0-2 node lab/revisit-cost/run.mjs`. Fixtures rebuilt here from the pins (lab/av1/fetch_data.sh dbts_b1; ingest/tools.sh; scripts/demo-series.sh): dbts_b1-q8-g8 23 208 296 B, as the run's 23 MB. Another 4-vCPU cloud host (Xeon 2.10 GHz), headless Chromium, software decode and GPU, relay on `LTE` on its own core; 9 rows, none void (relay p99 0.20 to 0.26 ms), all hold their arm.

| arm | steps waited, 50 ms count, per pass | steps whose frame was not decoded before the step, per pass | their wait p50, p90 ms | time on them per pass |
| --- | --- | --- | --- | --- |
| cache | 26, 27, 30 | 4, 2, 1 | 56, 178 | 0.3, 0.1, 0.1 s |
| AA | 22, 32, 21 | 1, 2, 1 | 79, 103 | 0.1, 0.2, 0.1 s |
| wire | 25, 20, 22 | 4, 4, 4 | 2378, 2986 | 8.4, 9.4, 10.1 s |

What reproduces: from the wire, four stalls of about 2.4 to 3 s a pass (the original 2686 / 3179 ms, 10.3 s a pass); from the cache, none past 0.2 s. What does not: the 50 ms count, 20 to 32 here against 7 to 11 in the run, because on this host a frame already decoded paints in about 50 ms (p50 48 to 52) against about 33 there. The count measures the host's paint, not a wait for a frame; that is B1. The K and M cells were not re-run.

## Result

REVISIT-COST's protocol, rows, sums and its K and M cells hold (re-derived from the rows; the protocol was committed before the first row and never changed). One blocker: cell S is read through a 50 ms count chosen after the run that counts paint on frames already decoded and hides the real stalls; read by the rows' own decodedBefore, a fast scroll back on `LTE` stalls about 10 s a pass from the wire against 0.1 to 0.3 s from the cache at G = 8 (and 8.4 s against 0 at G = 1), and the re-run reproduces it on a second host. So "at G = 8 the cache buys nothing" and "about 10 waits either way" are wrong for the scroll; "a faster store is not the lever" stands (the read is under 4 %). Fixtures and limits: two 4-vCPU cloud hosts, headless Chromium, software decode, one DBT volume, one shaped link; nothing for a phone. No owner decision.

**For the owner, in plain words.** The measurement of stepping back is sound: reading a kept frame from the device's storage is a few milliseconds and the rest is decoding, so a faster store would not help. But the scroll test was read the wrong way. It counted every step slower than 50 ms, and most of those were frames already decoded that simply took a moment to paint on a busy machine. Looking instead at the steps where the viewer really had to wait for a frame, the picture changes: scrolling quickly back over frames kept on the device, the reader hardly waits at all, a tenth to a third of a second over the whole scroll; asking the server again over a mobile-like link, the scroll freezes four times for two to three seconds each, about ten seconds in all. I re-ran that test on a second machine and got the same: 8 to 10 seconds from the server, under a third of a second from the device. So keeping frames on the device matters a great deal for a fast scroll back, even with groups of eight; the write-up should say so before it is relied on.
