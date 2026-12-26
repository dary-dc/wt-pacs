state: started
started: 2026-12-26 06:46 UTC
heartbeat: 2026-12-26 07:39 UTC
by: g11Zcjbf
outputs: claude/controller-candidate-tests e611dff58

## Resume

2026-12-26 07:39 UTC: 07:45 run done 07:06-07:39, 216 visits, none erred or VOID; rows+summary pushed; K3 missed (K1 1 % fill 3.30x K0; P50 loss 4.04 % with C 4.10 %); next: results section, design.md line, line doc, PR
2026-12-26 07:32 UTC: 07:34 counted run in round 4, 171 rows pushed; resume: same command with FIRST=<next round>
2026-12-26 07:23 UTC: 07:24 counted run in round 3, 115 rows pushed; resume: same command with FIRST=<next round>
2026-12-26 07:14 UTC: 07:15 counted run in round 1, 58 rows pushed; resume: same command with FIRST=<next round>
2026-12-26 07:06 UTC: 07:06 counted run restarted from round 0 (first start 06:56 stopped at visit 4: W4 trace empty, fetch.sh needs lab/link-recordings/rate_log_steps.py from 0c12a0c78 too; its 3 visits in rows-k3-stopped-2026-12-26.jsonl); rows to lab/controller-tests/rows-k3-2026-12-26.jsonl; resume: same command with FIRST=<next round>
2026-12-26 06:56 UTC: 06:57 counted run started (protocol 3f1f12c1b, pilot noted e611dff58), rows to lab/controller-tests/rows-k3-2026-12-26.jsonl, log /tmp/wt-queue/run.log; a resume reruns from the next round with FIRST=<k> and the same command (CANDIDATE_BIN=/tmp/wt-cand/target/release/series-server from controller-candidate 75e913092 --features lab-levers; series scripts/demo-series.sh demo-series dbts_b1; traces fetch.sh at 0c12a0c78; client wasm+ts builds; gen_dev_cert.sh)
2026-12-26 06:49 UTC: 06:58 K3 protocol pushed at 3f1f12c1b on claude/controller-candidate-tests (before any counted run); next: builds (main target/release, candidate /tmp/wt-cand), series (demo-series dbts_b1), traces (0c12a0c78 fetch.sh), then CANDIDATE_BIN=/tmp/wt-cand/target/release/series-server ARMS=C,B,Q LINKS=R1,R2,R1D,R2D,DEEP18,R1I,R2I,K0,K01,K1,P50,P30 RUNS=6 OUT=lab/controller-tests/rows-k3-2026-12-26.jsonl node lab/controller-tests/run.mjs
2026-12-26 06:47 UTC: claimed 06:47; branch claude/controller-candidate-tests from claude/controller-tests 624044379; next: build both binaries, write K3 protocol into docs/transport/evidence/controller-tests.md, push before first counted run
2026-12-26 06:46 UTC: claimed. Next: the brief.

## Result
