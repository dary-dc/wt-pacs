state: done
started: 2026-12-26 06:46 UTC
heartbeat: 2026-12-26 07:41 UTC
by: g11Zcjbf
outputs: claude/controller-candidate-tests e526f0f5a, PR #973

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

K3 is missed. Arm Q (`cubic-classify-bound`, built from controller-candidate 75e913092 with lab-levers) ran beside C (cubic-restart) and B (bbr) on 12 links: 216 visits in 6 Williams-ordered rounds, 07:06–07:39, none erred or VOID. Protocol pushed before the run at 3f1f12c1b.
Measured, as medians:
- iid 1 %: Q fills in 4 629 ms, 3.30 × the lossless K0's 1 404 ms; the rule allows 1.5, so this part is refuted. C took 10 900 ms and B 1 440. Q's six visits split: four at 2.7–5.4 s, two at C's pace (Q ÷ C 0.98–0.99).
- iid 0.1 %: Q 1.09 × K0, holds.
- 50 Mbit/s policer (20 packets): Q loses 4.04 %, over 3 %, so refuted, while C loses 4.10 % beside it. The decision's 0.23 % for Cubic does not hold for this fill. 30 Mbit/s policer: Q 1.84 %, holds.
- Jump wait on R1 and R2: Q ÷ C 0.99 and 1.03, holds. Deep buffers and after a pause: Q equals C.
- The losing arm was checked once for its build: no fault found, nothing rerun.
Fixtures: one 4-core container whose ceiling is about 41 Mbit/s (a 1.4 s fill is a bound there), headless Chromium, dbts_b1's AV1 view, a userspace relay with no CoDel, no phone.
Gate: it stops at check_links on 3 unresolved links that claude/release-v0 also has (docs/av1/queue.md, docs/cloud-queue.md). The steps before it pass; the row's own tests ran separately and pass. CI is on #973.
No fix row is appended: by the brief a miss means no tuning of the bound here. cubic-restart stays and sitting C runs it alone.
Owner: changing the candidate's 2 % bound (for example to a floor of one packet, as candidate-on-a-relay.md derives) is a new design, yours to ask for. The policer limit in §6 (Cubic at 0.23 %) needs restating for short fills.
