state: started
started: 2026-12-06 16:37 UTC
heartbeat: 2026-12-06 16:47 UTC
by: Po4CBwPc
outputs: findings in this file
## Resume
2026-12-06 16:38 UTC: registration order checked (8b679c4c3 15:14 before the rows; rule text unchanged after); cell T table and the rule (3) re-read re-derived identically by their scripts; README default matches frame-buffer.js/decoder.js. Findings drafted: M1 the hold test FAILS on dbts_b1 by its letter (script prints FAILS) while the page says only unresolved; T/shared2 is 1.019. Next: SLOW mutant and 9 position-balanced rounds of dbts_b1 (setup building in the container: lab/av1/fetch_data.sh dbts_b1 dbts_a1; ingest/tools.sh; cargo build --release -p series-server -p pack-series; scripts/demo-series.sh DIR dbts_b1 dbts_a1).
2026-12-06 16:47 UTC: SLOW mutant run (throttle stubbed: dbts_b1 fill 2921 -> 1001/1041 ms, killed); decoder threads (DedicatedWorker, dav1d-worker) seen in the cgroup. Rerun of dbts_b1 x3 arms, 9 rounds, all 6 orders + reversed cycle, running (/tmp script; rows land in lab/viewer/rows/client-calls-t-4x-review.jsonl on claude/client-calls-t-review).
