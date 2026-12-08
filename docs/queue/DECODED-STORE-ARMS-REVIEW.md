# DECODED-STORE-ARMS-REVIEW

state: started
started: 2026-12-08 23:17 UTC
heartbeat: 2026-12-08 23:56 UTC
by: xnfJKvbk
outputs: findings here

## Resume
2026-12-08 23:17 UTC: claimed. Next: read DECODED-STORE-ARMS's status, claude/cache-cold-read (lab/decoded-store/, cache-options.md §8.6-8.7), re-run the cloud cells blind, check the switches are absent from the product's default.
2026-12-08 23:19 UTC: the raw rows re-read independently (/tmp script, not summary.mjs): every number of cache-options.md §8.7's table matches. Found so far: the A/A in summary.mjs checks movements 1-5 only, with a 50 ms floor (§8.6: every cell); the let-go-unwritten count is per visit, not per movement 2 (rule iv); "DW by under a tenth" is 12 % at G 8. Running: the tip 77ee2a51e built in /tmp/v0 (README's setup), then one blind round GS=1,8 STEADY_S=120 into a -review rows file on claude/cache-cold-read.
2026-12-08 23:20 UTC: arm.test.mjs 6/6, mut.sh 7 of 7 killed on 77ee2a51e; two mutants of mine survive (exact slices written; a read landing on a held frame taken again). Pushed e739b8880 on claude/cache-cold-read: run.mjs reads D's counts around movement 2, summary.mjs gives "m2 let go unwritten"; §8.7 corrected (A/A's cells, DW 8-12 %). Next: the setup ends (fetch running), then TREE=/tmp/v0 DIR=/tmp/v0/demo-series GS=1,8 RUNS=1 FIRST=3 STEADY_S=120 OUT=lab/decoded-store/rows/cloud-2026-12-09-review.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/decoded-store/run.mjs from /home/user/ccr.
2026-12-08 23:25 UTC: setup done (host Xeon 2.10 GHz, 4 vCPU: not the 2.30 GHz host of rounds 0-2). Running the blind round 3 (both G, STEADY_S=120, about 45 min) into lab/decoded-store/rows/cloud-2026-12-09-review.jsonl on claude/cache-cold-read; if stalled, rerun only the missing G with GS=<g>.
2026-12-08 23:41 UTC: five visits of G 1 pushed. Found too: VOID relay visits are counted by summary.mjs (round 0 G 8 D1; this round's G 1 D1); dropping round 0's moves D1's G 8 fast-scroll stall 1751 to about 1683 ms, no order.
2026-12-08 23:56 UTC: the round's process hit this session's 30-minute limit after 9 visits; the three error rows its stop left are dropped (not the harness's). Running: GS=8 ARMS=M,AA,C RUNS=1 FIRST=3 into the same file (their order is not the rotation's).
