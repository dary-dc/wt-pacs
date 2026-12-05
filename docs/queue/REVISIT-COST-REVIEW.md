state: started
started: 2026-12-05 23:26 UTC
heartbeat: 2026-12-05 23:28 UTC
by: bn4Au8Gh
outputs: findings in this file, from claude/revisit-cost 91bb2fc80; not merged
## Resume
2026-12-05 23:28 UTC: the blind read is done (findings below, B1 a blocker). Next: re-run one cell. Steps: lab/av1/fetch_data.sh dbts_b1; cargo build --release -p series-server -p pack-series; ingest/tools.sh; bash client/transport/ts/build.sh; scripts/demo-series.sh demo-series dbts_b1; then TREE=. DIR=demo-series GS=8 CELLS=S RUNS=3 OUT=<scratch>/rerun.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/revisit-cost/run.mjs, on claude/revisit-cost 91bb2fc80. If the fixtures cannot be built here, say so with the error and close on the read alone.

## Findings so far (provisional until the re-run)

Read from claude/revisit-cost 91bb2fc80: docs/client/evidence/revisit-cost.md, lab/revisit-cost/run.mjs and summary.mjs, the 336 rows.

* Protocol before rows: holds. §1 committed 20:29:31 (3d4be6970) and never changed after (git diff 3d4be6970..91bb2fc80 on the file adds §2 and §3 only); the first row is stamped 20:38:52, round 0 of the pilot.
* Split sums: hold. Every counted K and M row (222) has its parts summing to its total exactly (max difference 0), no negative part; the parts are differences of the same stamps, so this is by construction.
* Medians, ratios, read share, A/A: re-derived from the rows; every number in §2's first table, the A/A 0.016, the ratios 1.30, 1.37, 1.20, 0.97, x3.43, and the void and arm-not-held counts (10, 6) match.
* **B1 (blocker): cell S's reading is wrong at G = 8 and understated at G = 1.** The rows record, per step, whether the frame was decoded before its step (decodedBefore). Counting only steps whose frame was not (the reader truly waited for it), per pass, median: G = 1 cache 0 steps, wire 26 (p50 320 ms each, about 8.4 s a pass); G = 8 cache 3 (p50 85 ms, about 0.3 s a pass), AA 4 (94 ms, 0.31 s), wire 4 (p50 2686 ms, p90 3179, about 10.3 s a pass). So from the wire a fast scroll back at G = 8 stalls about 2.7 s four times a pass; from the cache it does not. The doc's "G = 8 waits on about 10 steps whatever the source (p90 63 to 69 ms)" and Result item 5 and the owner's paragraph ("does not help at all in the middle of a group of eight") come from the 50 ms count, a threshold chosen at the summary, which at G = 8 counts mostly paint delays on frames already decoded (166 of cache's 227 waits, 74 of wire's 158) and whose p90 cannot see 4 stalls in 49 steps. At G = 1 the cache's 6 waits are all on frames already decoded (paint on a busy host), none a wait for a frame. Fix: report S by the steps that waited for their frame (decodedBefore false), their count and total time a pass; rewrite T5 and the premise: a faster store is not the lever (the read is under 4 %), but keeping the frames is, for a fast scroll back at both G (about 8 to 10 s a pass saved on LTE on this host); correct Result item 5, the owner's paragraph and docs/design/client.md's moved line.
* M1: 852 MB is 3.2 times 256 MiB (268.4 MB), not 3.3 (852 / 256 mixes MB and MiB).
* M2: the six excluded G = 1 S cache rows (pilot, old check) waited 4, 4, 4, 3, 13, 4 by the 50 ms count against a median 6 counted; excluding them does not move the reading. Say so in deviation (2).
* M3: K's arms in §1's table list `memory`, but the harness runs memory in M only (one per G, as §1's bullet says); the table should say so.
